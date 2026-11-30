"""Executa avaliação exploratória das fotos consentidas com o Gemini."""

from __future__ import annotations

import asyncio
import base64
import csv
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from backend.app.config import get_settings
from backend.app.gemini_client import GeminiClient, GeminiClientError
from backend.app.models import AnaliseFacialVLM, FormatoRosto

ROOT_DIR = Path(__file__).resolve().parents[2]
EVAL_DIR = ROOT_DIR / "backend" / "eval"
PHOTO_DIR = EVAL_DIR / "fotos"
SOURCES_CSV = EVAL_DIR / "fontes.csv"
LABELS_CSV = EVAL_DIR / "rotulos.csv"
PREDICTIONS_CSV = EVAL_DIR / "predicoes_gemini.csv"
REPORT_FILE = ROOT_DIR / "docs" / "avaliacao-resultados.md"

MODEL_ID = "gemini-3.5-flash-lite"
EXPECTED_IDS = tuple(f"F{number:02d}" for number in range(1, 11))
CANONICAL_FORMATS = frozenset(formato.value for formato in FormatoRosto)
NOT_APPLICABLE = frozenset({"nao_aplicavel", "não_aplicável"})
SOURCE_FIELDS = (
    "id_foto",
    "arquivo",
    "consentimento_obtido",
    "iluminacao",
    "observacao_sem_pii",
)
LABEL_FIELDS = (
    "id_foto",
    "avaliador_1_valido",
    "avaliador_1_formato",
    "avaliador_2_valido",
    "avaliador_2_formato",
    "consenso_valido",
    "consenso_formato",
)
PREDICTION_FIELDS = (
    "id_foto",
    "valido",
    "formato_predito",
    "confianca",
    "latencia_ms",
)
MIME_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
LIGHTING_VALUES = frozenset({"boa", "media", "ruim"})


class DatasetError(ValueError):
    """Erro explícito de estrutura ou conteúdo nos arquivos do dataset."""


@dataclass(frozen=True)
class Accuracy:
    total: int
    correct: int

    @property
    def percentage(self) -> float:
        return self.correct / self.total * 100


def _read_csv_index(path: Path, fields: tuple[str, ...]) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        if reader.fieldnames is None:
            raise DatasetError(f"CSV sem cabeçalho: {path}")

        missing_fields = set(fields).difference(reader.fieldnames)
        if missing_fields:
            raise DatasetError(
                f"Colunas ausentes em {path.name}: {', '.join(sorted(missing_fields))}"
            )

        rows: dict[str, dict[str, str]] = {}
        for line_number, raw_row in enumerate(reader, start=2):
            photo_id = (raw_row.get("id_foto") or "").strip()
            if photo_id not in EXPECTED_IDS:
                raise DatasetError(
                    f"ID inesperado em {path.name}, linha {line_number}: {photo_id!r}"
                )
            if photo_id in rows:
                raise DatasetError(f"ID duplicado em {path.name}: {photo_id}")
            rows[photo_id] = {
                field: (raw_row.get(field) or "").strip() for field in fields
            }

    missing_ids = set(EXPECTED_IDS).difference(rows)
    if missing_ids:
        raise DatasetError(
            f"IDs ausentes em {path.name}: {', '.join(sorted(missing_ids))}"
        )
    return rows


def _is_not_applicable(value: str) -> bool:
    return value.strip().casefold() in NOT_APPLICABLE


def _validate_labels(labels: Mapping[str, Mapping[str, str]]) -> None:
    boolean_fields = ("avaliador_1_valido", "consenso_valido")
    for photo_id in EXPECTED_IDS:
        row = labels[photo_id]
        for field in boolean_fields:
            value = row[field].casefold()
            if value and value not in {"true", "false"}:
                raise DatasetError(f"{field} inválido em {photo_id}: {row[field]!r}")

        second_valid = row["avaliador_2_valido"]
        if second_valid and not _is_not_applicable(second_valid):
            if second_valid.casefold() not in {"true", "false"}:
                raise DatasetError(
                    f"avaliador_2_valido inválido em {photo_id}: {second_valid!r}"
                )

        for field in ("avaliador_1_formato", "consenso_formato"):
            value = row[field].casefold()
            if value and value not in CANONICAL_FORMATS:
                raise DatasetError(f"{field} inválido em {photo_id}: {row[field]!r}")

        second_format = row["avaliador_2_formato"]
        if (
            second_format
            and not _is_not_applicable(second_format)
            and second_format.casefold() not in CANONICAL_FORMATS
        ):
            raise DatasetError(
                f"avaliador_2_formato inválido em {photo_id}: {second_format!r}"
            )


def _validate_sources(sources: Mapping[str, Mapping[str, str]]) -> None:
    for photo_id in EXPECTED_IDS:
        row = sources[photo_id]
        if row["consentimento_obtido"].casefold() != "sim":
            raise DatasetError(
                f"Consentimento não confirmado para {photo_id}; nenhuma imagem será enviada."
            )

        lighting = row["iluminacao"].casefold()
        if lighting and lighting not in LIGHTING_VALUES:
            raise DatasetError(
                f"Iluminação inválida em {photo_id}: use boa, media ou ruim."
            )

        filename = row["arquivo"]
        image_path = Path(filename)
        if (
            not filename
            or image_path.name != filename
            or image_path.stem != photo_id
            or image_path.suffix.lower() not in MIME_TYPES
        ):
            raise DatasetError(
                f"Nome de arquivo inválido em fontes.csv para {photo_id}: {filename!r}"
            )
        if not (PHOTO_DIR / image_path).is_file():
            raise DatasetError(f"Arquivo de foto não encontrado para {photo_id}: {filename}")


def has_complete_consensus(labels: Mapping[str, Mapping[str, str]]) -> bool:
    for photo_id in EXPECTED_IDS:
        value = labels[photo_id]["consenso_formato"].casefold()
        if not value:
            return False
        if value not in CANONICAL_FORMATS:
            raise DatasetError(
                f"consenso_formato inválido em {photo_id}: "
                f"{labels[photo_id]['consenso_formato']!r}"
            )
    return True


def calculate_accuracy(
    predictions: Mapping[str, Mapping[str, str]],
    labels: Mapping[str, Mapping[str, str]],
) -> Accuracy | None:
    comparisons: list[bool] = []
    for photo_id in EXPECTED_IDS:
        row = labels.get(photo_id)
        reference = row["consenso_formato"].casefold() if row else ""
        if not reference:
            continue
        if reference not in CANONICAL_FORMATS:
            raise DatasetError(
                f"consenso_formato inválido em {photo_id}: {reference!r}"
            )
        prediction = predictions.get(photo_id)
        if prediction is None:
            raise DatasetError(f"Predição ausente para {photo_id}.")
        predicted_format = prediction["formato_predito"].casefold()
        comparisons.append(predicted_format == reference)

    if not comparisons:
        return None
    return Accuracy(
        total=len(comparisons),
        correct=sum(comparisons),
    )


def calculate_interrater_agreement(
    labels: Mapping[str, Mapping[str, str]],
) -> tuple[int, int] | None:
    comparisons: list[bool] = []
    for photo_id in EXPECTED_IDS:
        row = labels.get(photo_id)
        if row is None:
            continue
        second_format = row["avaliador_2_formato"]
        if not second_format or _is_not_applicable(second_format):
            continue

        first_format = row["avaliador_1_formato"].casefold()
        second_format = second_format.casefold()
        if first_format not in CANONICAL_FORMATS:
            continue
        if second_format not in CANONICAL_FORMATS:
            raise DatasetError(
                f"avaliador_2_formato inválido em {photo_id}: {second_format!r}"
            )
        comparisons.append(first_format == second_format)

    if not comparisons:
        return None
    return sum(comparisons), len(comparisons)


def prediction_to_row(
    photo_id: str,
    analysis: AnaliseFacialVLM,
    latency_ms: int,
) -> dict[str, str]:
    return {
        "id_foto": photo_id,
        "valido": str(analysis.rosto_valido).lower(),
        "formato_predito": (
            analysis.formato_rosto.value if analysis.formato_rosto is not None else ""
        ),
        "confianca": "",
        "latencia_ms": str(latency_ms),
    }


def _write_predictions(rows: Mapping[str, Mapping[str, str]]) -> None:
    PREDICTIONS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with PREDICTIONS_CSV.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=PREDICTION_FIELDS)
        writer.writeheader()
        writer.writerows(rows[photo_id] for photo_id in EXPECTED_IDS if photo_id in rows)


def _lighting_for_report(row: Mapping[str, str]) -> str:
    return row["iluminacao"] or "não informada"


def _render_report(
    predictions: Mapping[str, Mapping[str, str]],
    sources: Mapping[str, Mapping[str, str]],
    labels: Mapping[str, Mapping[str, str]],
    accuracy: Accuracy,
) -> str:
    agreement = calculate_interrater_agreement(labels)
    if agreement is None:
        agreement_text = (
            "Não calculada: não há rótulos de um segundo avaliador independente "
            "(campos vazios ou `nao_aplicavel`)."
        )
    else:
        agreement_matches, agreement_total = agreement
        agreement_percentage = agreement_matches / agreement_total * 100
        agreement_text = (
            f"{agreement_matches}/{agreement_total} pares concordantes "
            f"({agreement_percentage:.1f}%)."
        )

    table_rows: list[str] = []
    lighting_totals: dict[str, list[int]] = {}
    errors: list[str] = []
    for photo_id in EXPECTED_IDS:
        reference = labels[photo_id]["consenso_formato"].casefold()
        prediction = predictions[photo_id]["formato_predito"].casefold()
        correct = prediction == reference
        lighting = _lighting_for_report(sources[photo_id])
        table_rows.append(
            f"| {photo_id} | {reference} | {prediction or 'sem formato'} | "
            f"{'sim' if correct else 'não'} | {lighting} |"
        )
        light_counts = lighting_totals.setdefault(lighting, [0, 0])
        light_counts[0] += 1
        if not correct:
            light_counts[1] += 1
            errors.append(
                f"- `{photo_id}`: referência `{reference}`, previsão "
                f"`{prediction or 'sem formato'}`, iluminação `{lighting}`."
            )

    lighting_rows = [
        f"| {lighting} | {counts[0]} | {counts[1]} |"
        for lighting, counts in sorted(lighting_totals.items())
    ]
    error_summary = (
        "\n".join(errors)
        if errors
        else "Nenhuma divergência de formato observada nesta amostra."
    )
    correct_rate = accuracy.correct / accuracy.total * 100

    return "\n".join(
        [
            "# Avaliação Exploratória (n=10)",
            "",
            f"- **Modelo:** `{MODEL_ID}`.",
            f"- **Acurácia observada de formato:** {accuracy.correct}/{accuracy.total} "
            f"({correct_rate:.1f}%).",
            f"- **Concordância entre avaliadores:** {agreement_text}",
            "",
            "## Resultados por foto",
            "",
            "| ID | Referência | Predição | Acerto | Iluminação |",
            "| :--- | :--- | :--- | :--- | :--- |",
            *table_rows,
            "",
            "## Iluminação",
            "",
            "| Condição | Casos avaliados | Erros de formato |",
            "| :--- | ---: | ---: |",
            *lighting_rows,
            "",
            "## Casos de erro",
            "",
            error_summary,
            "",
            "## Nota metodológica e limitações",
            "",
            "Esta é uma avaliação exploratória de uma amostra reduzida de 10 fotos, "
            "sem pretensão de generalizar os resultados. A rotina compara as predições "
            "com `consenso_formato` em `rotulos.csv`; ela não cria rótulos de referência "
            "a partir das próprias predições. Não houve segundo avaliador humano "
            "independente quando os campos do avaliador 2 estão vazios ou marcados "
            "como `nao_aplicavel`, portanto não se calcula concordância nesse caso. "
            "A confirmação de revisão dos rótulos pelo autor deve ser registrada "
            "pelos responsáveis pelo dataset.",
            "",
            "O schema `AnaliseFacialVLM` não fornece uma confiança calibrada. Por isso, "
            "a coluna `confianca` em `predicoes_gemini.csv` fica vazia e nenhum valor "
            "de confiança é estimado.",
            "",
        ]
    )


async def run_evaluation() -> None:
    sources = _read_csv_index(SOURCES_CSV, SOURCE_FIELDS)
    labels = _read_csv_index(LABELS_CSV, LABEL_FIELDS)
    _validate_sources(sources)
    _validate_labels(labels)

    settings = get_settings()
    if not settings.gemini_api_key:
        raise DatasetError(
            "GEMINI_API_KEY não configurada no .env; nenhuma foto foi enviada."
        )

    client = GeminiClient(api_key=settings.gemini_api_key, model=MODEL_ID)
    predictions: dict[str, dict[str, str]] = {}
    _write_predictions(predictions)

    for photo_id in EXPECTED_IDS:
        source = sources[photo_id]
        filename = source["arquivo"]
        image_path = PHOTO_DIR / filename
        image_mime_type = MIME_TYPES[image_path.suffix.lower()]
        image_base64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
        started_at = time.perf_counter()
        try:
            analysis, _ = await client.analisar_rosto_vlm(
                imagem_base64=image_base64,
                imagem_mime_type=image_mime_type,
            )
        except GeminiClientError:
            _write_predictions(predictions)
            raise

        latency_ms = round((time.perf_counter() - started_at) * 1000)
        prediction = prediction_to_row(photo_id, analysis, latency_ms)
        predictions[photo_id] = prediction
        _write_predictions(predictions)
        print(
            f"{photo_id}: valido={prediction['valido']}, "
            f"formato={prediction['formato_predito'] or 'sem formato'}, "
            f"confianca=N/D, latencia_ms={latency_ms}"
        )

    if not has_complete_consensus(labels):
        pending_ids = [
            photo_id
            for photo_id in EXPECTED_IDS
            if not labels[photo_id]["consenso_formato"]
        ]
        print(
            f"Predições salvas em {PREDICTIONS_CSV}. "
            "Consenso pendente para "
            f"{', '.join(pending_ids)}. O relatório não foi atualizado."
        )
        return

    accuracy = calculate_accuracy(predictions, labels)
    if accuracy is None:
        raise DatasetError("Não há rótulos de consenso para calcular a acurácia.")
    REPORT_FILE.write_text(
        _render_report(predictions, sources, labels, accuracy),
        encoding="utf-8",
    )
    print(f"Relatório atualizado em {REPORT_FILE}.")


def main() -> None:
    try:
        asyncio.run(run_evaluation())
    except (DatasetError, GeminiClientError, OSError) as exc:
        print(f"Erro na avaliação: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()

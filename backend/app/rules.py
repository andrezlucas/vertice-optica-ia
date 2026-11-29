"""Motor deterministico puro de filtragem optica, visagismo e pontuacao."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from pydantic import TypeAdapter

from backend.app.models import (
    Armacao,
    ArmacaoRanqueada,
    CategoriaUso,
    DetalheScore,
    FaixaGrau,
    FormatoArmacao,
    FormatoRosto,
    MaterialArmacao,
    MaterialPreferido,
    QuizInput,
    ResultadoMotor,
    TipoAro,
    TipoLente,
)

MATERIAIS_METALICOS = frozenset(
    {MaterialArmacao.METAL, MaterialArmacao.TITANIO, MaterialArmacao.MISTO}
)

ALTURA_MIN_MULTIFOCAL_MM = 30  # [PREMISSA: validar com optico]

SCORE_ROSTO_PRIORIZADA = 50
SCORE_ROSTO_NEUTRA = 30
SCORE_ROSTO_EVITADA = 10

SCORE_ESTILO_MATCH = 30
SCORE_ESTILO_DIVERGENTE = 10

SCORE_MATERIAL_MATCH = 20
SCORE_MATERIAL_DIVERGENTE = 5

# Heuristica de visagismo definida em docs/01-regras-de-negocio.md (nao validada por optico).
MATRIZ_VISAGISMO: dict[
    FormatoRosto, tuple[frozenset[FormatoArmacao], frozenset[FormatoArmacao]]
] = {
    FormatoRosto.REDONDO: (
        frozenset(
            {
                FormatoArmacao.RETANGULAR,
                FormatoArmacao.QUADRADA,
                FormatoArmacao.GEOMETRICA,
                FormatoArmacao.WAYFARER,
            }
        ),
        frozenset({FormatoArmacao.REDONDA, FormatoArmacao.OVAL}),
    ),
    FormatoRosto.QUADRADO: (
        frozenset(
            {
                FormatoArmacao.REDONDA,
                FormatoArmacao.OVAL,
                FormatoArmacao.AVIADOR,
                FormatoArmacao.GATINHO,
            }
        ),
        frozenset({FormatoArmacao.QUADRADA, FormatoArmacao.RETANGULAR}),
    ),
    FormatoRosto.OVAL: (
        frozenset(
            {
                FormatoArmacao.AVIADOR,
                FormatoArmacao.RETANGULAR,
                FormatoArmacao.REDONDA,
                FormatoArmacao.GEOMETRICA,
                FormatoArmacao.WAYFARER,
            }
        ),
        frozenset(),
    ),
    FormatoRosto.CORACAO: (
        frozenset(
            {
                FormatoArmacao.AVIADOR,
                FormatoArmacao.REDONDA,
                FormatoArmacao.OVAL,
            }
        ),
        frozenset({FormatoArmacao.GATINHO, FormatoArmacao.WAYFARER}),
    ),
    FormatoRosto.DIAMANTE: (
        frozenset(
            {
                FormatoArmacao.OVAL,
                FormatoArmacao.GATINHO,
                FormatoArmacao.RETANGULAR,
            }
        ),
        frozenset({FormatoArmacao.QUADRADA}),
    ),
    FormatoRosto.RETANGULAR: (
        frozenset(
            {
                FormatoArmacao.QUADRADA,
                FormatoArmacao.AVIADOR,
                FormatoArmacao.REDONDA,
            }
        ),
        frozenset({FormatoArmacao.RETANGULAR}),
    ),
}


def carregar_catalogo(caminho: Path | None = None) -> list[Armacao]:
    """Carrega e valida o catalogo JSON via schema Pydantic."""
    alvo = caminho or Path(__file__).resolve().parents[1] / "data" / "catalogo.json"
    dados = json.loads(alvo.read_text(encoding="utf-8"))
    return TypeAdapter(list[Armacao]).validate_python(dados)


def filtrar_elegiveis(catalogo: Iterable[Armacao], quiz: QuizInput) -> list[Armacao]:
    """Aplica exclusivamente filtros rigidos de estoque, uso e restricoes opticas."""
    elegiveis: list[Armacao] = []
    for item in catalogo:
        # RN01: estoque ativo obrigatorio
        if not item.ativo or item.estoque <= 0:
            continue
        # RN02: categoria deve corresponder ao uso selecionado
        if item.categoria != quiz.uso:
            continue
        # RN03: grau alto exige suporte estrutural e aro fechado
        if (
            quiz.uso == CategoriaUso.GRAU
            and quiz.faixa_grau == FaixaGrau.ALTO
            and (not item.suporta_grau_alto or item.tipo_aro != TipoAro.FECHADO)
        ):
            continue
        # RN04: multifocal exige altura minima de aro >= ALTURA_MIN_MULTIFOCAL_MM
        if (
            quiz.uso == CategoriaUso.GRAU
            and quiz.tipo_lente == TipoLente.MULTIFOCAL
            and item.altura_aro_mm < ALTURA_MIN_MULTIFOCAL_MM
        ):
            continue
        elegiveis.append(item)
    return elegiveis


def _calcular_subscore_rosto(
    formato_rosto: FormatoRosto, formato_armacao: FormatoArmacao
) -> tuple[int, str]:
    priorizadas, evitadas = MATRIZ_VISAGISMO[formato_rosto]
    if formato_armacao in priorizadas:
        return SCORE_ROSTO_PRIORIZADA, "priorizada"
    if formato_armacao in evitadas:
        return SCORE_ROSTO_EVITADA, "evitada"
    return SCORE_ROSTO_NEUTRA, "neutra"


def _calcular_subscore_material(
    preferencia: MaterialPreferido, material_item: MaterialArmacao
) -> int:
    if preferencia == MaterialPreferido.INDIFERENTE:
        return SCORE_MATERIAL_MATCH
    if preferencia == MaterialPreferido.ACETATO:
        return (
            SCORE_MATERIAL_MATCH
            if material_item == MaterialArmacao.ACETATO
            else SCORE_MATERIAL_DIVERGENTE
        )
    if preferencia == MaterialPreferido.METAL:
        return (
            SCORE_MATERIAL_MATCH
            if material_item in MATERIAIS_METALICOS
            else SCORE_MATERIAL_DIVERGENTE
        )
    return SCORE_MATERIAL_DIVERGENTE


def calcular_score(
    item: Armacao, formato_rosto: FormatoRosto, quiz: QuizInput
) -> ArmacaoRanqueada:
    """Calcula score deterministico (faixa real de 25 a 100 pontos) com sub-scores explicitos."""
    sub_rosto, classificacao = _calcular_subscore_rosto(
        formato_rosto, item.formato_armacao
    )
    sub_estilo = (
        SCORE_ESTILO_MATCH if item.estilo == quiz.estilo else SCORE_ESTILO_DIVERGENTE
    )
    sub_material = _calcular_subscore_material(quiz.material_preferido, item.material)

    detalhe = DetalheScore(
        subscore_rosto=sub_rosto,
        subscore_estilo=sub_estilo,
        subscore_material=sub_material,
        classificacao_rosto=classificacao,  # type: ignore[arg-type]
    )
    return ArmacaoRanqueada(
        armacao=item,
        score_total=sub_rosto + sub_estilo + sub_material,
        detalhe_score=detalhe,
    )


def recomendar_armacoes(
    catalogo: Iterable[Armacao],
    formato_rosto: FormatoRosto,
    quiz: QuizInput,
    limite: int = 3,
) -> ResultadoMotor:
    """Filtra, pontua e ordena ate `limite` armacoes elegiveis do catalogo."""
    elegiveis = filtrar_elegiveis(catalogo, quiz)
    total = len(elegiveis)

    if total == 0:
        return ResultadoMotor(
            total_elegiveis_opticos=0,
            recomendacoes=[],
            aviso_pool_reduzido=(
                "Nenhuma armacao disponivel atende simultaneamente as restricoes "
                "opticas selecionadas."
            ),
        )

    ranqueadas = [calcular_score(item, formato_rosto, quiz) for item in elegiveis]
    ranqueadas.sort(
        key=lambda r: (
            -r.score_total,
            -r.detalhe_score.subscore_rosto,
            -r.armacao.estoque,
            r.armacao.sku,
        )
    )
    selecionadas = ranqueadas[:limite]

    aviso = None
    if total < limite:
        aviso = (
            f"Exibindo {total} opcoes compativeis com todas as restricoes opticas "
            "(pool inferior a 3 itens no estoque)."
        )

    return ResultadoMotor(
        total_elegiveis_opticos=total,
        recomendacoes=selecionadas,
        aviso_pool_reduzido=aviso,
    )

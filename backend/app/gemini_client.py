"""Cliente HTTP para chamadas ao Gemini API via backend (nunca exposto ao navegador)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import httpx
from pydantic import BaseModel, Field, ValidationError

from backend.app.models import (
    AnaliseFacialVLM,
    ArmacaoRanqueada,
    QuizInput,
)

PROMPT_FACIAL_VERSION = "visagismo-facial-v2"
PROMPT_JUSTIFICATIVA_VERSION = "visagismo-justificativa-v2"

SYSTEM_PROMPT_FACIAL = (
    "Voce e um especialista em antropometria facial para consultoria optica.\n"
    "Analise a imagem enviada e extraia exclusivamente os atributos geometricos "
    "solicitados no JSON Schema.\n"
    "Regras obrigatorias:\n"
    "1. Se nao houver exatamente 1 rosto humano frontal nitido, se o rosto estiver "
    "muito inclinado ou se a pessoa usar oculos escuros cobrindo os olhos, defina "
    "rosto_valido = false e explique objetivamente em motivo_invalido.\n"
    "2. Quando rosto_valido = true, preencha formato_rosto (redondo, quadrado, oval, "
    "coracao, diamante, retangular), largura_aparente (estreita, media, larga) e "
    "altura_ponte_nasal (baixa, media, alta) em minusculo sem acentos.\n"
    "3. Nao infira idade, genero, etnia, subtom de pele nem dados sensiveis.\n"
    "4. Escreva observacoes_visagismo em no maximo 2 frases curtas sem usar travessao."
)

SYSTEM_PROMPT_JUSTIFICATIVA = (
    "Voce e um consultor optico explicando armacoes ja selecionadas pelo motor de regras.\n"
    "Para cada SKU informado, escreva 1 a 2 frases curtas conectando o formato do rosto, "
    "o estilo e as restricoes opticas do cliente com os atributos da armacao.\n"
    "Nunca sugira SKUs externos nem utilize travessao."
)


@dataclass(frozen=True)
class UsageMeta:
    """Metadados de consumo de tokens e custo calculado em USD."""

    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_input_usd: float
    cost_output_usd: float
    cost_total_usd: float


class GeminiClientError(Exception):
    """Erro estruturado em chamadas de IA para mapeamento HTTP transparente."""

    def __init__(self, error_code: str, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.error_code = error_code
        self.status_code = status_code
        self.detail = detail


class _JustificativaSKU(BaseModel):
    sku: str = Field(..., min_length=1)
    justificativa: str = Field(..., min_length=5)


class _JustificativasOutput(BaseModel):
    resumo_consultoria: str = Field(..., min_length=5)
    justificativas: list[_JustificativaSKU]


def calcular_custo_usd(
    model: str, input_tokens: int, output_tokens: int
) -> tuple[float, float, float]:
    """Calcula custo separado de entrada/saida conforme ai.google.dev (29/11/2026)."""
    if "flash-lite" in model.lower():
        rate_in, rate_out = 0.10, 0.40
    else:
        rate_in, rate_out = 0.30, 2.50
    cost_in = round((input_tokens / 1_000_000) * rate_in, 8)
    cost_out = round((output_tokens / 1_000_000) * rate_out, 8)
    return cost_in, cost_out, round(cost_in + cost_out, 8)


def _extrair_usage(model: str, data: dict[str, Any]) -> UsageMeta:
    meta = data.get("usageMetadata") or {}
    in_tok = int(meta.get("promptTokenCount") or 0)
    out_tok = int(meta.get("candidatesTokenCount") or 0)
    tot_tok = int(meta.get("totalTokenCount") or (in_tok + out_tok))
    c_in, c_out, c_tot = calcular_custo_usd(model, in_tok, out_tok)
    return UsageMeta(
        input_tokens=in_tok,
        output_tokens=out_tok,
        total_tokens=tot_tok,
        cost_input_usd=c_in,
        cost_output_usd=c_out,
        cost_total_usd=c_tot,
    )


def _extrair_texto_resposta(data: dict[str, Any]) -> str:
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GeminiClientError(
            "AI_SCHEMA_ERROR",
            502,
            "Resposta do modelo nao contem candidato de texto valido.",
        ) from exc
    if not isinstance(text, str) or not text.strip():
        raise GeminiClientError(
            "AI_SCHEMA_ERROR", 502, "Resposta vazia recebida do modelo de IA."
        )
    return text


class GeminiClient:
    """Cliente assincrono para extracao facial (VLM) e justificativas (LLM)."""

    def __init__(self, api_key: str, model: str, timeout_s: float = 45.0) -> None:
        self.api_key = api_key
        self.model = model
        self.timeout_s = timeout_s

    async def _post_generate_content(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise GeminiClientError(
                "AI_UNAVAILABLE",
                503,
                "GEMINI_API_KEY nao configurada no backend (.env).",
            )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }
        try:
            transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0")
            async with httpx.AsyncClient(
                timeout=self.timeout_s,
                transport=transport,
            ) as client:
                resp = await client.post(url, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            raise GeminiClientError(
                "AI_TIMEOUT", 504, "Tempo esgotado na comunicacao com a API de IA."
            ) from exc
        except httpx.HTTPError as exc:
            raise GeminiClientError(
                "AI_UNAVAILABLE", 503, f"Falha de rede ao consultar IA: {exc}"
            ) from exc

        if resp.status_code >= 500 or resp.status_code == 429:
            raise GeminiClientError(
                "AI_UNAVAILABLE",
                503,
                f"Provedor de IA indisponivel (HTTP {resp.status_code}).",
            )
        if resp.status_code >= 400:
            raise GeminiClientError(
                "AI_UNAVAILABLE",
                503,
                f"Erro na requisicao ao provedor de IA (HTTP {resp.status_code}).",
            )
        try:
            return resp.json()
        except ValueError as exc:
            raise GeminiClientError(
                "AI_SCHEMA_ERROR", 502, "Resposta da API de IA nao e um JSON valido."
            ) from exc

    async def analisar_rosto_vlm(
        self,
        imagem_base64: str,
        imagem_mime_type: str,
        imagem_lateral_base64: str | None = None,
    ) -> tuple[AnaliseFacialVLM, UsageMeta]:
        """Executa extracao geometrica facial estruturada e valida com Pydantic."""
        user_parts: list[dict[str, Any]] = [
            {"text": "Analise a imagem facial frontal para consultoria optica."},
            {
                "inlineData": {
                    "mimeType": imagem_mime_type,
                    "data": imagem_base64,
                }
            },
        ]
        if imagem_lateral_base64:
            user_parts.append(
                {
                    "inlineData": {
                        "mimeType": "image/jpeg",
                        "data": imagem_lateral_base64,
                    }
                }
            )

        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT_FACIAL}]},
            "contents": [{"role": "user", "parts": user_parts}],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "rosto_valido": {"type": "BOOLEAN"},
                        "motivo_invalido": {"type": "STRING"},
                        "formato_rosto": {
                            "type": "STRING",
                            "enum": [
                                "redondo",
                                "quadrado",
                                "oval",
                                "coracao",
                                "diamante",
                                "retangular",
                            ],
                        },
                        "largura_aparente": {
                            "type": "STRING",
                            "enum": ["estreita", "media", "larga"],
                        },
                        "altura_ponte_nasal": {
                            "type": "STRING",
                            "enum": ["baixa", "media", "alta"],
                        },
                        "observacoes_visagismo": {"type": "STRING"},
                    },
                    "required": [
                        "rosto_valido",
                        "motivo_invalido",
                        "formato_rosto",
                        "largura_aparente",
                        "altura_ponte_nasal",
                        "observacoes_visagismo",
                    ],
                },
            },
        }
        raw = await self._post_generate_content(payload)
        usage = _extrair_usage(self.model, raw)
        text = _extrair_texto_resposta(raw)
        try:
            parsed = AnaliseFacialVLM.model_validate_json(text)
        except (ValidationError, ValueError) as exc:
            raise GeminiClientError(
                "AI_SCHEMA_ERROR",
                502,
                f"Saida facial fora do schema canonico: {exc}",
            ) from exc
        return parsed, usage

    async def gerar_justificativas_llm(
        self,
        analise: AnaliseFacialVLM,
        quiz: QuizInput,
        selecionadas: list[ArmacaoRanqueada],
    ) -> tuple[str, dict[str, str], UsageMeta]:
        """Gera resumo consultivo e justificativas apenas para os SKUs ja eleitos."""
        skus_info = [
            {
                "sku": r.armacao.sku,
                "nome": r.armacao.nome,
                "formato_armacao": r.armacao.formato_armacao.value,
                "material": r.armacao.material.value,
                "tipo_aro": r.armacao.tipo_aro.value,
                "estilo": r.armacao.estilo.value,
                "classificacao_rosto": r.detalhe_score.classificacao_rosto,
                "score_total": r.score_total,
            }
            for r in selecionadas
        ]
        prompt_user = json.dumps(
            {
                "perfil_facial": {
                    "formato_rosto": (
                        analise.formato_rosto.value if analise.formato_rosto else ""
                    ),
                    "largura_aparente": (
                        analise.largura_aparente.value
                        if analise.largura_aparente
                        else ""
                    ),
                    "altura_ponte_nasal": (
                        analise.altura_ponte_nasal.value
                        if analise.altura_ponte_nasal
                        else ""
                    ),
                    "observacoes_visagismo": analise.observacoes_visagismo,
                },
                "quiz": quiz.model_dump(mode="json"),
                "skus_selecionados": skus_info,
            },
            ensure_ascii=False,
        )
        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT_JUSTIFICATIVA}]},
            "contents": [{"role": "user", "parts": [{"text": prompt_user}]}],
            "generationConfig": {
                "temperature": 0.3,
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "resumo_consultoria": {"type": "STRING"},
                        "justificativas": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "sku": {"type": "STRING"},
                                    "justificativa": {"type": "STRING"},
                                },
                                "required": ["sku", "justificativa"],
                            },
                        },
                    },
                    "required": ["resumo_consultoria", "justificativas"],
                },
            },
        }
        raw = await self._post_generate_content(payload)
        usage = _extrair_usage(self.model, raw)
        text = _extrair_texto_resposta(raw)
        try:
            parsed = _JustificativasOutput.model_validate_json(text)
        except (ValidationError, ValueError) as exc:
            raise GeminiClientError(
                "AI_SCHEMA_ERROR",
                502,
                f"Saida de justificativas fora do schema: {exc}",
            ) from exc

        mapa = {item.sku: item.justificativa for item in parsed.justificativas}
        for r in selecionadas:
            if r.armacao.sku not in mapa:
                raise GeminiClientError(
                    "AI_SCHEMA_ERROR",
                    502,
                    f"Justificativa ausente para SKU eleito {r.armacao.sku}.",
                )
        return parsed.resumo_consultoria, mapa, usage

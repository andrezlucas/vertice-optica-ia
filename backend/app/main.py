"""API FastAPI do consultor Visagismo IA (proxy de IA + motor deterministico)."""

from __future__ import annotations

import base64
import binascii
from pathlib import Path
from typing import Optional
import uuid

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse, JSONResponse

from backend.app.config import Settings, get_settings
from backend.app.gemini_client import GeminiClient, GeminiClientError
from backend.app.models import (
    Armacao,
    ErrorResponse,
    PerfilFacialResponse,
    RecomendacaoItemResponse,
    RecomendarRequest,
    RecomendarResponse,
)
from backend.app.rules import carregar_catalogo, recomendar_armacoes

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_HTML = ROOT_DIR / "visagismo_ia_consultor_ptico_inteligente_mvp.html"

app = FastAPI(
    title="Visagismo IA API",
    version="2.0.0",
    description="Proxy de analise facial com motor deterministico de recomendacao optica.",
)


def _sanitizar(texto: str) -> str:
    return texto.replace("\u2014", "-").replace("\u2013", "-")


def _error_response(
    status_code: int, error_code: str, detail: str, trace_id: Optional[str] = None
) -> JSONResponse:
    body = ErrorResponse(error_code=error_code, detail=detail, trace_id=trace_id)
    return JSONResponse(status_code=status_code, content=body.model_dump())


def _validar_imagem_base64(b64_str: str) -> None:
    try:
        raw_bytes = base64.b64decode(b64_str, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise GeminiClientError(
            "INVALID_IMAGE_FORMAT", 400, "Imagem em base64 invalida ou corrompida."
        ) from exc
    if len(raw_bytes) == 0:
        raise GeminiClientError(
            "INVALID_IMAGE_FORMAT", 400, "Imagem enviada esta vazia."
        )
    if len(raw_bytes) > MAX_IMAGE_BYTES:
        raise GeminiClientError(
            "IMAGE_TOO_LARGE", 413, "Imagem excede o limite maximo de 5 MB."
        )


def get_catalogo_dependency() -> list[Armacao]:
    """Carrega e armazena em cache o catalogo JSON na inicializacao."""
    if not hasattr(app.state, "catalogo"):
        app.state.catalogo = carregar_catalogo()
    return app.state.catalogo


def get_gemini_dependency(
    settings: Settings = Depends(get_settings),
) -> GeminiClient:
    """Fornece o cliente Gemini configurado via variaveis de ambiente."""
    return GeminiClient(api_key=settings.gemini_api_key, model=settings.gemini_model)


@app.get("/", include_in_schema=False)
def servir_frontend() -> FileResponse:
    """Serve o frontend HTML diretamente para evitar atritos de CORS."""
    return FileResponse(FRONTEND_HTML)


@app.get("/health")
def health(catalogo: list[Armacao] = Depends(get_catalogo_dependency)) -> dict:
    """Verifica saude da API e contagem de SKUs carregados."""
    return {"status": "ok", "catalogo_skus": len(catalogo)}


@app.get("/api/v1/catalogo", response_model=list[Armacao])
def listar_catalogo(
    catalogo: list[Armacao] = Depends(get_catalogo_dependency),
) -> list[Armacao]:
    """Retorna as armacoes carregadas de /backend/data/catalogo.json."""
    return catalogo


@app.post(
    "/api/v1/recomendar",
    response_model=RecomendarResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
)
async def recomendar(
    req: RecomendarRequest,
    catalogo: list[Armacao] = Depends(get_catalogo_dependency),
    gemini: GeminiClient = Depends(get_gemini_dependency),
):
    """Recebe foto + quiz, consulta VLM em RAM e aplica motor deterministico."""
    trace_id = uuid.uuid4().hex

    if not req.lgpd_aceito:
        return _error_response(
            400,
            "CONSENT_REQUIRED",
            "Aceite LGPD obrigatorio antes de enviar a imagem.",
            trace_id,
        )

    img_b64: Optional[str] = req.imagem_base64
    lat_b64: Optional[str] = req.imagem_lateral_base64
    req.imagem_base64 = ""
    req.imagem_lateral_base64 = None

    try:
        _validar_imagem_base64(img_b64)
        if lat_b64:
            _validar_imagem_base64(lat_b64)

        analise, _usage_vlm = await gemini.analisar_rosto_vlm(
            imagem_base64=img_b64,
            imagem_mime_type=req.imagem_mime_type,
            imagem_lateral_base64=lat_b64,
        )
    except GeminiClientError as exc:
        return _error_response(exc.status_code, exc.error_code, exc.detail, trace_id)
    finally:
        # Descarte explicito da imagem em RAM logo apos leitura pelo VLM
        img_b64 = None
        lat_b64 = None

    if not analise.rosto_valido or analise.formato_rosto is None:
        motivo = _sanitizar(
            analise.motivo_invalido
            or "Nao identificamos um rosto frontal nitido sem oculos escuros."
        )
        return _error_response(422, "INVALID_FACE", motivo, trace_id)

    resultado = recomendar_armacoes(catalogo, analise.formato_rosto, req.quiz)

    if not resultado.recomendacoes:
        perfil = PerfilFacialResponse(
            formato_rosto=analise.formato_rosto,
            largura_aparente=analise.largura_aparente,  # type: ignore[arg-type]
            altura_ponte_nasal=analise.altura_ponte_nasal,  # type: ignore[arg-type]
            resumo_consultoria=_sanitizar(analise.observacoes_visagismo),
        )
        return RecomendarResponse(
            trace_id=trace_id,
            perfil_facial=perfil,
            recomendacoes=[],
            aviso_pool_reduzido=resultado.aviso_pool_reduzido,
        )

    try:
        resumo, mapa_justificativas, _usage_llm = await gemini.gerar_justificativas_llm(
            analise, req.quiz, resultado.recomendacoes
        )
    except GeminiClientError as exc:
        return _error_response(exc.status_code, exc.error_code, exc.detail, trace_id)

    perfil = PerfilFacialResponse(
        formato_rosto=analise.formato_rosto,
        largura_aparente=analise.largura_aparente,  # type: ignore[arg-type]
        altura_ponte_nasal=analise.altura_ponte_nasal,  # type: ignore[arg-type]
        resumo_consultoria=_sanitizar(resumo),
    )

    itens_resp = [
        RecomendacaoItemResponse(
            sku=r.armacao.sku,
            nome=r.armacao.nome,
            marca=r.armacao.marca,
            categoria=r.armacao.categoria,
            formato_armacao=r.armacao.formato_armacao,
            material=r.armacao.material,
            tipo_aro=r.armacao.tipo_aro,
            altura_aro_mm=r.armacao.altura_aro_mm,
            suporta_grau_alto=r.armacao.suporta_grau_alto,
            cor_armacao=r.armacao.cor_armacao,
            cor_hex=r.armacao.cor_hex,
            preco=r.armacao.preco,
            estoque=r.armacao.estoque,
            match_percentual=r.score_total,
            detalhe_score=r.detalhe_score,
            justificativa=_sanitizar(mapa_justificativas[r.armacao.sku]),
        )
        for r in resultado.recomendacoes
    ]

    return RecomendarResponse(
        trace_id=trace_id,
        perfil_facial=perfil,
        recomendacoes=itens_resp,
        aviso_pool_reduzido=resultado.aviso_pool_reduzido,
    )

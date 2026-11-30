"""API FastAPI do consultor Visagismo IA (proxy de IA + motor deterministico + Langfuse)."""

from __future__ import annotations

import base64
import binascii
from pathlib import Path
import time
from typing import Optional
import uuid

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.config import Settings, get_settings
from backend.app.gemini_client import (
    GeminiClient,
    GeminiClientError,
    PROMPT_FACIAL_VERSION,
    PROMPT_JUSTIFICATIVA_VERSION,
)
from backend.app.models import (
    Armacao,
    AlturaPonteNasal,
    DemoRequest,
    DemoResponse,
    ErrorResponse,
    FeedbackRequest,
    FormatoRosto,
    LarguraAparente,
    PerfilFacialResponse,
    RecomendacaoItemResponse,
    RecomendarRequest,
    RecomendarResponse,
)
from backend.app.rules import carregar_catalogo, recomendar_armacoes
from backend.app.telemetry import TelemetryClient

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT_DIR / "frontend"
FRONTEND_HTML = FRONTEND_DIR / "index.html"

app = FastAPI(
    title="Visagismo IA API",
    version="2.0.0",
    description="Proxy de analise facial com motor deterministico e observabilidade Langfuse.",
)
app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR), name="frontend")
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")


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


def get_telemetry_dependency(
    settings: Settings = Depends(get_settings),
) -> TelemetryClient:
    """Fornece o cliente de telemetria Langfuse configurado via ambiente."""
    return TelemetryClient.from_settings(settings)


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
    telemetry: TelemetryClient = Depends(get_telemetry_dependency),
):
    """Recebe foto + quiz, consulta VLM em RAM, aplica motor e registra no Langfuse."""
    session_id = uuid.uuid4().hex
    quiz_dict = req.quiz.model_dump(mode="json")

    with telemetry.iniciar_trace(session_id=session_id, quiz_resumo=quiz_dict) as root:
        trace_id = str(getattr(root, "trace_id", "") or session_id)

        if not req.lgpd_aceito:
            root.update(
                level="WARNING",
                output={"error_code": "CONSENT_REQUIRED"},
            )
            telemetry.flush()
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
        except GeminiClientError as exc:
            img_b64 = None
            lat_b64 = None
            root.update(level="WARNING", output={"error_code": exc.error_code})
            telemetry.flush()
            return _error_response(exc.status_code, exc.error_code, exc.detail, trace_id)

        t_vlm = time.perf_counter()
        with telemetry.iniciar_observacao(
            as_type="generation",
            name="extracao_facial_vlm",
            model=gemini.model,
            version=PROMPT_FACIAL_VERSION,
            input_data={
                "imagem_mime_type": req.imagem_mime_type,
                "possui_foto_lateral": bool(lat_b64),
            },
        ) as gen_facial:
            try:
                analise, usage_vlm = await gemini.analisar_rosto_vlm(
                    imagem_base64=img_b64,
                    imagem_mime_type=req.imagem_mime_type,
                    imagem_lateral_base64=lat_b64,
                )
                lat_vlm_ms = max(1, int((time.perf_counter() - t_vlm) * 1000))
                telemetry.atualizar_generation(
                    gen_facial,
                    output_data=analise.model_dump(mode="json"),
                    usage=usage_vlm,
                    latency_ms=lat_vlm_ms,
                    prompt_version=PROMPT_FACIAL_VERSION,
                )
            except GeminiClientError as exc:
                lat_vlm_ms = max(1, int((time.perf_counter() - t_vlm) * 1000))
                telemetry.atualizar_generation(
                    gen_facial,
                    output_data={"error_code": exc.error_code, "detail": exc.detail},
                    latency_ms=lat_vlm_ms,
                    prompt_version=PROMPT_FACIAL_VERSION,
                    level="ERROR",
                    status_message=exc.detail,
                )
                if exc.error_code == "AI_SCHEMA_ERROR":
                    telemetry.registrar_score(
                        trace_id=trace_id,
                        name="schema_valido",
                        value=0,
                        data_type="BOOLEAN",
                        comment=exc.detail,
                    )
                root.update(
                    level="ERROR",
                    status_message=exc.detail,
                    output={"error_code": exc.error_code},
                )
                telemetry.flush()
                return _error_response(
                    exc.status_code, exc.error_code, exc.detail, trace_id
                )
            finally:
                # Descarte explicito da imagem em RAM logo apos leitura pelo VLM
                img_b64 = None
                lat_b64 = None

        telemetry.registrar_score(
            trace_id=trace_id,
            name="schema_valido",
            value=1,
            data_type="BOOLEAN",
        )

        if not analise.rosto_valido or analise.formato_rosto is None:
            motivo = _sanitizar(
                analise.motivo_invalido
                or "Nao identificamos um rosto frontal nitido sem oculos escuros."
            )
            root.update(
                level="WARNING",
                output={"error_code": "INVALID_FACE", "motivo": motivo},
            )
            telemetry.flush()
            return _error_response(422, "INVALID_FACE", motivo, trace_id)

        t_motor = time.perf_counter()
        with telemetry.iniciar_observacao(
            as_type="span",
            name="motor_regras_deterministico",
            input_data={
                "formato_rosto": analise.formato_rosto.value,
                "quiz": quiz_dict,
            },
        ) as span_motor:
            resultado = recomendar_armacoes(catalogo, analise.formato_rosto, req.quiz)
            lat_motor_ms = max(1, int((time.perf_counter() - t_motor) * 1000))
            skus_eleitos = [r.armacao.sku for r in resultado.recomendacoes]
            span_motor.update(
                output={
                    "total_elegiveis_opticos": resultado.total_elegiveis_opticos,
                    "skus": skus_eleitos,
                    "scores": [r.score_total for r in resultado.recomendacoes],
                    "latency_ms": lat_motor_ms,
                }
            )

        if not resultado.recomendacoes:
            perfil = PerfilFacialResponse(
                formato_rosto=analise.formato_rosto,
                largura_aparente=analise.largura_aparente,  # type: ignore[arg-type]
                altura_ponte_nasal=analise.altura_ponte_nasal,  # type: ignore[arg-type]
                resumo_consultoria=_sanitizar(analise.observacoes_visagismo),
            )
            root.update(
                output={
                    "status": "NO_ELIGIBLE_FRAMES",
                    "formato_rosto": analise.formato_rosto.value,
                }
            )
            telemetry.flush()
            return RecomendarResponse(
                trace_id=trace_id,
                perfil_facial=perfil,
                recomendacoes=[],
                aviso_pool_reduzido=resultado.aviso_pool_reduzido,
            )

        t_llm = time.perf_counter()
        with telemetry.iniciar_observacao(
            as_type="generation",
            name="geracao_justificativa",
            model=gemini.model,
            version=PROMPT_JUSTIFICATIVA_VERSION,
            input_data={
                "formato_rosto": analise.formato_rosto.value,
                "skus": skus_eleitos,
            },
        ) as gen_just:
            try:
                resumo, mapa_just, usage_llm = await gemini.gerar_justificativas_llm(
                    analise, req.quiz, resultado.recomendacoes
                )
                lat_llm_ms = max(1, int((time.perf_counter() - t_llm) * 1000))
                telemetry.atualizar_generation(
                    gen_just,
                    output_data={"resumo": resumo, "skus": list(mapa_just.keys())},
                    usage=usage_llm,
                    latency_ms=lat_llm_ms,
                    prompt_version=PROMPT_JUSTIFICATIVA_VERSION,
                )
            except GeminiClientError as exc:
                lat_llm_ms = max(1, int((time.perf_counter() - t_llm) * 1000))
                telemetry.atualizar_generation(
                    gen_just,
                    output_data={"error_code": exc.error_code, "detail": exc.detail},
                    latency_ms=lat_llm_ms,
                    prompt_version=PROMPT_JUSTIFICATIVA_VERSION,
                    level="ERROR",
                    status_message=exc.detail,
                )
                root.update(
                    level="ERROR",
                    status_message=exc.detail,
                    output={"error_code": exc.error_code},
                )
                telemetry.flush()
                return _error_response(
                    exc.status_code, exc.error_code, exc.detail, trace_id
                )

        skus_catalogo = {item.sku for item in catalogo if item.ativo and item.estoque > 0}
        todos_elegiveis = all(sku in skus_catalogo for sku in skus_eleitos)
        telemetry.registrar_score(
            trace_id=trace_id,
            name="sku_elegivel",
            value=1 if todos_elegiveis else 0,
            data_type="NUMERIC",
        )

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
                justificativa=_sanitizar(mapa_just[r.armacao.sku]),
            )
            for r in resultado.recomendacoes
        ]

        root.update(
            output={
                "status": "SUCCESS",
                "formato_rosto": analise.formato_rosto.value,
                "skus_recomendados": skus_eleitos,
            }
        )
        telemetry.flush()

        return RecomendarResponse(
            trace_id=trace_id,
            perfil_facial=perfil,
            recomendacoes=itens_resp,
            aviso_pool_reduzido=resultado.aviso_pool_reduzido,
        )


@app.post("/api/v1/feedback")
def registrar_feedback(
    req: FeedbackRequest,
    telemetry: TelemetryClient = Depends(get_telemetry_dependency),
) -> dict:
    """Envia score user_satisfaction (0 ou 1) para o trace real no Langfuse."""
    telemetry.registrar_score(
        trace_id=req.trace_id,
        name="user_satisfaction",
        value=req.score,
        data_type="NUMERIC",
    )
    telemetry.flush()
    return {
        "status": "recorded",
        "trace_id": req.trace_id,
        "score_name": "user_satisfaction",
        "value": req.score,
        "langfuse_enabled": telemetry.enabled,
    }


@app.post("/api/v1/demo", response_model=DemoResponse)
def resultado_demo(
    req: DemoRequest,
    settings: Settings = Depends(get_settings),
    catalogo: list[Armacao] = Depends(get_catalogo_dependency),
) -> DemoResponse:
    """Gera um exemplo deterministico sem imagem, IA, trace ou telemetria."""
    if not settings.demo_mode_allowed:
        raise HTTPException(
            status_code=403,
            detail="Modo Demo desativado pela configuracao do servidor.",
        )

    resultado = recomendar_armacoes(catalogo, FormatoRosto.OVAL, req.quiz)
    recomendacoes = [
        RecomendacaoItemResponse(
            sku=ranqueada.armacao.sku,
            nome=ranqueada.armacao.nome,
            marca=ranqueada.armacao.marca,
            categoria=ranqueada.armacao.categoria,
            formato_armacao=ranqueada.armacao.formato_armacao,
            material=ranqueada.armacao.material,
            tipo_aro=ranqueada.armacao.tipo_aro,
            altura_aro_mm=ranqueada.armacao.altura_aro_mm,
            suporta_grau_alto=ranqueada.armacao.suporta_grau_alto,
            cor_armacao=ranqueada.armacao.cor_armacao,
            cor_hex=ranqueada.armacao.cor_hex,
            preco=ranqueada.armacao.preco,
            estoque=ranqueada.armacao.estoque,
            match_percentual=ranqueada.score_total,
            detalhe_score=ranqueada.detalhe_score,
            justificativa="Justificativa ilustrativa do Modo Demo.",
        )
        for ranqueada in resultado.recomendacoes
    ]
    return DemoResponse(
        perfil_facial=PerfilFacialResponse(
            formato_rosto=FormatoRosto.OVAL,
            largura_aparente=LarguraAparente.MEDIA,
            altura_ponte_nasal=AlturaPonteNasal.MEDIA,
            resumo_consultoria="Perfil facial fixo apresentado apenas como exemplo.",
        ),
        recomendacoes=recomendacoes,
        aviso_pool_reduzido=resultado.aviso_pool_reduzido,
    )

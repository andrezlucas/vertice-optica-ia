"""Testes da API FastAPI usando mock completo do cliente Gemini (sem rede)."""

import base64
from typing import Generator

from fastapi.testclient import TestClient
import pytest

from backend.app.config import Settings, get_settings
from backend.app.gemini_client import GeminiClientError, UsageMeta
from backend.app.main import app, get_catalogo_dependency, get_gemini_dependency
from backend.app.models import (
    AlturaPonteNasal,
    AnaliseFacialVLM,
    FormatoRosto,
    LarguraAparente,
)

FAKE_IMG_B64 = base64.b64encode(b"fake-jpeg-bytes-for-unit-test").decode("ascii")


class FakeGeminiSuccess:
    """Mock deterministico de sucesso para VLM + LLM."""

    def __init__(self, formato: FormatoRosto = FormatoRosto.QUADRADO) -> None:
        self.model = "gemini-2.5-flash"
        self.formato = formato

    async def analisar_rosto_vlm(
        self, imagem_base64: str, imagem_mime_type: str, imagem_lateral_base64=None
    ):
        return (
            AnaliseFacialVLM(
                rosto_valido=True,
                motivo_invalido="",
                formato_rosto=self.formato,
                largura_aparente=LarguraAparente.MEDIA,
                altura_ponte_nasal=AlturaPonteNasal.MEDIA,
                observacoes_visagismo="Maxilar definido e proporcoes equilibradas.",
            ),
            UsageMeta(800, 80, 880, 0.00024, 0.0002, 0.00044),
        )

    async def gerar_justificativas_llm(self, analise, quiz, selecionadas):
        mapa = {
            r.armacao.sku: f"Armacao {r.armacao.nome} escolhida pelo motor de regras."
            for r in selecionadas
        }
        return (
            "Formas suaves equilibram os angulos do rosto.",
            mapa,
            UsageMeta(300, 120, 420, 0.00009, 0.0003, 0.00039),
        )


class FakeGeminiInvalidFace(FakeGeminiSuccess):
    async def analisar_rosto_vlm(
        self, imagem_base64: str, imagem_mime_type: str, imagem_lateral_base64=None
    ):
        return (
            AnaliseFacialVLM(
                rosto_valido=False,
                motivo_invalido="Oculos escuros cobrindo os olhos.",
            ),
            UsageMeta(700, 30, 730, 0.00021, 0.000075, 0.000285),
        )


class FakeGeminiError:
    def __init__(self, exc: GeminiClientError) -> None:
        self.model = "gemini-2.5-flash"
        self.exc = exc

    async def analisar_rosto_vlm(self, *args, **kwargs):
        raise self.exc


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    yield TestClient(app)
    app.dependency_overrides.clear()


def _payload_base(lgpd: bool = True, uso: str = "grau") -> dict:
    quiz = (
        {
            "estilo": "moderno",
            "uso": "grau",
            "faixa_grau": "alto",
            "tipo_lente": "multifocal",
            "material_preferido": "indiferente",
        }
        if uso == "grau"
        else {
            "estilo": "classico",
            "uso": "solar",
            "faixa_grau": "nao_se_aplica",
            "tipo_lente": "solar_sem_grau",
            "material_preferido": "metal",
        }
    )
    return {
        "lgpd_aceito": lgpd,
        "imagem_base64": FAKE_IMG_B64,
        "imagem_mime_type": "image/jpeg",
        "quiz": quiz,
    }


def _settings_for_demo(enabled: bool) -> Settings:
    return Settings(
        gemini_api_key="",
        gemini_model="gemini-2.5-flash",
        langfuse_public_key="",
        langfuse_secret_key="",
        langfuse_base_url="https://cloud.langfuse.com",
        demo_mode_allowed=enabled,
    )


def test_catalogo_retorna_24_itens(client: TestClient) -> None:
    resp = client.get("/api/v1/catalogo")
    assert resp.status_code == 200
    assert len(resp.json()) == 24


def test_demo_gera_exemplo_sem_imagem_ou_trace(client: TestClient) -> None:
    app.dependency_overrides[get_settings] = lambda: _settings_for_demo(True)
    resp = client.post("/api/v1/demo", json={"quiz": _payload_base()["quiz"]})

    assert resp.status_code == 200
    data = resp.json()
    assert data["perfil_facial"]["formato_rosto"] == "oval"
    assert len(data["recomendacoes"]) == 3
    assert "trace_id" not in data


def test_demo_bloqueado_quando_desativado_no_servidor(client: TestClient) -> None:
    app.dependency_overrides[get_settings] = lambda: _settings_for_demo(False)
    resp = client.post("/api/v1/demo", json={"quiz": _payload_base()["quiz"]})

    assert resp.status_code == 403
    assert resp.json()["detail"] == "Modo Demo desativado pela configuracao do servidor."


def test_demo_retorna_lista_vazia_quando_nao_ha_catalogo(
    client: TestClient,
) -> None:
    app.dependency_overrides[get_settings] = lambda: _settings_for_demo(True)
    app.dependency_overrides[get_catalogo_dependency] = lambda: []
    resp = client.post("/api/v1/demo", json={"quiz": _payload_base()["quiz"]})

    assert resp.status_code == 200
    assert resp.json()["recomendacoes"] == []


def test_rejeita_sem_consentimento_lgpd(client: TestClient) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiSuccess()
    resp = client.post("/api/v1/recomendar", json=_payload_base(lgpd=False))
    assert resp.status_code == 400
    assert resp.json()["error_code"] == "CONSENT_REQUIRED"


def test_rejeita_base64_invalido_e_imagem_acima_5mb(client: TestClient) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiSuccess()

    bad = _payload_base()
    bad["imagem_base64"] = "nao-e-base64-valido!!!"
    resp_bad = client.post("/api/v1/recomendar", json=bad)
    assert resp_bad.status_code == 400
    assert resp_bad.json()["error_code"] == "INVALID_IMAGE_FORMAT"

    big = _payload_base()
    big["imagem_base64"] = base64.b64encode(b"x" * (5 * 1024 * 1024 + 1)).decode(
        "ascii"
    )
    resp_big = client.post("/api/v1/recomendar", json=big)
    assert resp_big.status_code == 413
    assert resp_big.json()["error_code"] == "IMAGE_TOO_LARGE"


def test_rosto_invalido_retorna_422_sem_recomendacoes(client: TestClient) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiInvalidFace()
    resp = client.post("/api/v1/recomendar", json=_payload_base())
    assert resp.status_code == 422
    assert resp.json()["error_code"] == "INVALID_FACE"


def test_falha_ia_retorna_erro_transparente_nunca_oval_falso(
    client: TestClient,
) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiError(
        GeminiClientError("AI_UNAVAILABLE", 503, "API fora do ar")
    )
    resp = client.post("/api/v1/recomendar", json=_payload_base())
    assert resp.status_code == 503
    body = resp.json()
    assert body["error_code"] == "AI_UNAVAILABLE"
    assert "recomendacoes" not in body


def test_recomendacao_sucesso_aplica_motor_e_retorna_top3(client: TestClient) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiSuccess(
        FormatoRosto.QUADRADO
    )
    resp = client.post("/api/v1/recomendar", json=_payload_base(uso="grau"))
    assert resp.status_code == 200
    data = resp.json()
    assert data["perfil_facial"]["formato_rosto"] == "quadrado"
    assert "subtom_pele" not in data["perfil_facial"]
    assert len(data["recomendacoes"]) == 3
    for rec in data["recomendacoes"]:
        assert rec["categoria"] == "grau"
        assert rec["suporta_grau_alto"] is True
        assert rec["tipo_aro"] == "fechado"
        assert rec["altura_aro_mm"] >= 30

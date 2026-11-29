"""Testes da integracao Langfuse (mock completo, sem chamadas de rede)."""

from contextlib import contextmanager
import json
import logging
from typing import Any, Generator

from fastapi.testclient import TestClient
import pytest

from backend.app.config import Settings
from backend.app.gemini_client import GeminiClientError
from backend.app.main import app, get_gemini_dependency, get_telemetry_dependency
from backend.app.models import FormatoRosto
from backend.app.telemetry import TelemetryClient
from backend.tests.test_api import FAKE_IMG_B64, FakeGeminiError, FakeGeminiSuccess


class FakeSpan:
    """Stub de LangfuseSpan/LangfuseGeneration para inspecao em testes."""

    def __init__(self, trace_id: str, name: str, as_type: str, kwargs: dict[str, Any]):
        self.trace_id = trace_id
        self.name = name
        self.as_type = as_type
        self.init_kwargs = kwargs
        self.updates: list[dict[str, Any]] = []

    def update(self, **kwargs: Any) -> None:
        self.updates.append(kwargs)


class FakeLangfuseSDK:
    """Simula o cliente Langfuse v5 em memoria."""

    def __init__(self) -> None:
        self.observations: list[FakeSpan] = []
        self.scores: list[dict[str, Any]] = []
        self.flushed = 0

    @contextmanager
    def start_as_current_observation(self, **kwargs: Any):
        span = FakeSpan(
            trace_id="lf-real-trace-abc123",
            name=kwargs["name"],
            as_type=kwargs.get("as_type", "span"),
            kwargs=kwargs,
        )
        self.observations.append(span)
        yield span

    def create_score(self, **kwargs: Any) -> None:
        self.scores.append(kwargs)

    def flush(self) -> None:
        self.flushed += 1


@pytest.fixture()
def fake_langfuse(monkeypatch: pytest.MonkeyPatch) -> Generator[FakeLangfuseSDK, None, None]:
    sdk = FakeLangfuseSDK()

    @contextmanager
    def _noop_propagate(**kwargs: Any):
        yield

    monkeypatch.setattr("backend.app.telemetry.propagate_attributes", _noop_propagate)
    app.dependency_overrides[get_telemetry_dependency] = lambda: TelemetryClient(
        langfuse_client=sdk, enabled=True
    )
    yield sdk
    app.dependency_overrides.clear()


def _payload_valido() -> dict[str, Any]:
    return {
        "lgpd_aceito": True,
        "imagem_base64": FAKE_IMG_B64,
        "imagem_mime_type": "image/jpeg",
        "quiz": {
            "estilo": "moderno",
            "uso": "grau",
            "faixa_grau": "leve_medio",
            "tipo_lente": "visao_simples",
            "material_preferido": "acetato",
        },
    }


def test_langfuse_registra_trace_spans_generations_sem_imagem(
    fake_langfuse: FakeLangfuseSDK,
) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiSuccess(
        FormatoRosto.REDONDO
    )
    client = TestClient(app)
    resp = client.post("/api/v1/recomendar", json=_payload_valido())
    assert resp.status_code == 200
    assert resp.json()["trace_id"] == "lf-real-trace-abc123"

    nomes = [obs.name for obs in fake_langfuse.observations]
    assert nomes == [
        "consultoria_visagismo",
        "extracao_facial_vlm",
        "motor_regras_deterministico",
        "geracao_justificativa",
    ]

    # Garante que nenhuma imagem em base64 foi enviada ao Langfuse
    serialized = json.dumps(
        [
            {"init": obs.init_kwargs, "updates": obs.updates}
            for obs in fake_langfuse.observations
        ]
    )
    assert FAKE_IMG_B64 not in serialized

    # Verifica tokens/custo na generation facial
    gen_facial = fake_langfuse.observations[1]
    assert gen_facial.as_type == "generation"
    assert gen_facial.updates[0]["usage_details"]["total"] == 880
    assert gen_facial.updates[0]["cost_details"]["total"] > 0

    # Verifica scores automaticos
    score_names = {s["name"]: s["value"] for s in fake_langfuse.scores}
    assert score_names["schema_valido"] == 1
    assert score_names["sku_elegivel"] == 1
    assert fake_langfuse.flushed >= 1


def test_langfuse_registra_score_zero_em_schema_error(
    fake_langfuse: FakeLangfuseSDK,
) -> None:
    app.dependency_overrides[get_gemini_dependency] = lambda: FakeGeminiError(
        GeminiClientError("AI_SCHEMA_ERROR", 502, "JSON fora do schema")
    )
    client = TestClient(app)
    resp = client.post("/api/v1/recomendar", json=_payload_valido())
    assert resp.status_code == 502

    assert any(
        s["name"] == "schema_valido" and s["value"] == 0 for s in fake_langfuse.scores
    )
    assert fake_langfuse.observations[1].updates[0]["level"] == "ERROR"


def test_feedback_endpoint_envia_user_satisfaction_ao_langfuse(
    fake_langfuse: FakeLangfuseSDK,
) -> None:
    client = TestClient(app)
    resp = client.post(
        "/api/v1/feedback",
        json={"trace_id": "lf-real-trace-abc123", "score": 1},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "recorded"
    assert body["langfuse_enabled"] is True
    assert fake_langfuse.scores == [
        {
            "trace_id": "lf-real-trace-abc123",
            "name": "user_satisfaction",
            "value": 1,
            "data_type": "NUMERIC",
            "comment": None,
        }
    ]


def test_sem_chaves_langfuse_emite_aviso_explicito_e_app_sobe(
    caplog: pytest.LogCaptureFixture,
) -> None:
    settings = Settings(
        gemini_api_key="",
        gemini_model="gemini-2.5-flash",
        langfuse_public_key="",
        langfuse_secret_key="",
        langfuse_base_url="https://cloud.langfuse.com",
        demo_mode_allowed=True,
    )
    with caplog.at_level(logging.WARNING):
        telemetry = TelemetryClient.from_settings(settings)

    assert telemetry.enabled is False
    assert any("Chaves do Langfuse ausentes" in rec.message for rec in caplog.records)

    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200

"""Integracao com Langfuse SDK v3+ (v5.2.0) sem envio de imagens ou PII."""

from __future__ import annotations

from contextlib import contextmanager, nullcontext
import logging
from typing import Any, Iterator, Optional
import uuid

from langfuse import get_client, propagate_attributes

from backend.app.config import Settings
from backend.app.gemini_client import UsageMeta

logger = logging.getLogger(__name__)


class _NoOpSpan:
    """Span local usado quando as chaves do Langfuse nao estao configuradas."""

    def __init__(self, trace_id: str) -> None:
        self.trace_id = trace_id

    def update(self, **kwargs: Any) -> None:
        return None


class TelemetryClient:
    """Encapsula tracing e scores do Langfuse garantindo ausencia de PII/imagens."""

    def __init__(
        self,
        langfuse_client: Optional[Any] = None,
        enabled: bool = False,
    ) -> None:
        self._client = langfuse_client
        self.enabled = enabled and (langfuse_client is not None)

    @classmethod
    def from_settings(cls, settings: Settings) -> "TelemetryClient":
        """Inicializa cliente real apenas quando chaves Langfuse estao presentes."""
        if settings.langfuse_public_key and settings.langfuse_secret_key:
            return cls(langfuse_client=get_client(), enabled=True)
        logger.warning(
            "Chaves do Langfuse ausentes (LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY); "
            "aplicacao iniciada sem envio de traces ao Langfuse."
        )
        return cls(langfuse_client=None, enabled=False)

    @contextmanager
    def iniciar_trace(
        self, session_id: str, quiz_resumo: dict[str, Any]
    ) -> Iterator[Any]:
        """Abre trace raiz `consultoria_visagismo` com propagacao de sessao."""
        if not self.enabled or self._client is None:
            yield _NoOpSpan(trace_id=uuid.uuid4().hex)
            return

        with self._client.start_as_current_observation(
            as_type="span",
            name="consultoria_visagismo",
            input={"quiz": quiz_resumo},
        ) as root_span:
            with propagate_attributes(
                session_id=session_id,
                trace_name="consultoria_visagismo",
            ):
                yield root_span

    @contextmanager
    def iniciar_observacao(
        self,
        *,
        as_type: str,
        name: str,
        input_data: dict[str, Any],
        model: Optional[str] = None,
        version: Optional[str] = None,
    ) -> Iterator[Any]:
        """Abre span ou generation filho mantendo contexto OpenTelemetry ativo."""
        if not self.enabled or self._client is None:
            with nullcontext(_NoOpSpan(trace_id="")) as noop:
                yield noop
            return

        kwargs: dict[str, Any] = {
            "as_type": as_type,
            "name": name,
            "input": input_data,
        }
        if model is not None:
            kwargs["model"] = model
        if version is not None:
            kwargs["version"] = version

        with self._client.start_as_current_observation(**kwargs) as obs:
            yield obs

    def atualizar_generation(
        self,
        obs: Any,
        *,
        output_data: Any,
        usage: Optional[UsageMeta] = None,
        latency_ms: int,
        prompt_version: str,
        level: str = "DEFAULT",
        status_message: Optional[str] = None,
    ) -> None:
        """Registra saida, tokens, custo USD e latencia em uma generation."""
        update_kwargs: dict[str, Any] = {
            "output": output_data,
            "metadata": {"latency_ms": latency_ms, "prompt_version": prompt_version},
            "level": level,
        }
        if status_message is not None:
            update_kwargs["status_message"] = status_message
        if usage is not None:
            update_kwargs["usage_details"] = {
                "input": usage.input_tokens,
                "output": usage.output_tokens,
                "total": usage.total_tokens,
            }
            update_kwargs["cost_details"] = {
                "input": usage.cost_input_usd,
                "output": usage.cost_output_usd,
                "total": usage.cost_total_usd,
            }
        obs.update(**update_kwargs)

    def registrar_score(
        self,
        *,
        trace_id: str,
        name: str,
        value: float,
        data_type: str = "NUMERIC",
        comment: Optional[str] = None,
    ) -> None:
        """Envia score ao Langfuse associado ao trace_id."""
        if not self.enabled or self._client is None:
            return
        self._client.create_score(
            trace_id=trace_id,
            name=name,
            value=value,
            data_type=data_type,
            comment=comment,
        )

    def flush(self) -> None:
        """Forca envio dos eventos pendentes ao servidor Langfuse."""
        if self.enabled and self._client is not None:
            self._client.flush()

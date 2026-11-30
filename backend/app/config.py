"""Configuracao de ambiente do backend Visagismo IA."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Variaveis de ambiente carregadas exclusivamente no servidor."""

    gemini_api_key: str
    gemini_model: str
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_base_url: str
    demo_mode_allowed: bool


def get_settings() -> Settings:
    """Carrega configuracoes atuais do .env e do ambiente do processo."""
    load_dotenv(override=False)
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        or "gemini-3.5-flash-lite",
        langfuse_public_key=os.getenv("LANGFUSE_PUBLIC_KEY", "").strip(),
        langfuse_secret_key=os.getenv("LANGFUSE_SECRET_KEY", "").strip(),
        langfuse_base_url=os.getenv(
            "LANGFUSE_BASE_URL", "https://cloud.langfuse.com"
        ).strip()
        or "https://cloud.langfuse.com",
        demo_mode_allowed=os.getenv("DEMO_MODE_ALLOWED", "true").lower() == "true",
    )

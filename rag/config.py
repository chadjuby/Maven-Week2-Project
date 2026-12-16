"""Settings loaded from .env and the process environment."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EMBED_MODEL = "nomic-embed-text"
CHAT_TEMPERATURE = 0
CHAT_TIMEOUT_SECONDS = 120

_REQUIRED = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY", "EMBED_BASE_URL")


class ConfigError(Exception):
    """Raised with a readable message when configuration is missing or wrong.

    Messages name variables only; they never include values.
    """


@dataclass(frozen=True)
class Settings:
    llm_base_url: str
    llm_model: str
    llm_api_key: str = field(repr=False)
    embed_base_url: str
    embed_model: str = DEFAULT_EMBED_MODEL
    chat_temperature: int = CHAT_TEMPERATURE
    chat_timeout: int = CHAT_TIMEOUT_SECONDS

    @property
    def masked_api_key(self) -> str:
        return "set" if self.llm_api_key else "not set"


def load_settings(env_file: Path | str | None = None) -> Settings:
    """Read settings from an env file (default: repo .env), then os.environ.

    Real environment variables override the file.
    """
    path = Path(env_file) if env_file is not None else ROOT / ".env"
    values = dict(dotenv_values(path)) if path.exists() else {}
    for key in (*_REQUIRED, "EMBED_MODEL"):
        if key in os.environ:
            values[key] = os.environ[key]

    def get(key: str) -> str:
        return (values.get(key) or "").strip()

    missing = [k for k in _REQUIRED if not get(k)]
    if missing:
        raise ConfigError(
            "Missing settings: "
            + ", ".join(missing)
            + ". Copy .env.example to .env and fill them in."
        )

    llm_url = get("LLM_BASE_URL").rstrip("/")
    embed_url = get("EMBED_BASE_URL").rstrip("/")
    if not llm_url.endswith("/v1"):
        raise ConfigError("LLM_BASE_URL must end in /v1.")
    if embed_url.endswith("/v1"):
        raise ConfigError(
            "EMBED_BASE_URL must not end in /v1 (Ollama's native address, e.g. http://host:11434)."
        )

    return Settings(
        llm_base_url=llm_url,
        llm_model=get("LLM_MODEL"),
        llm_api_key=get("LLM_API_KEY"),
        embed_base_url=embed_url,
        embed_model=get("EMBED_MODEL") or DEFAULT_EMBED_MODEL,
    )

from __future__ import annotations

import os
from pathlib import Path
from pydantic import BaseModel


AI_ENGINE_ENV_KEYS = (
    "BOOKFLOW_AI_ENGINE_BASE_URL",
    "BOOKFLOW_AI_ENGINE_API_KEY",
    "BOOKFLOW_AI_ENGINE_NAME",
)

DEFAULT_CORS_ALLOW_ORIGIN_REGEX = r"^https?://(localhost|127\.0\.0\.1|\[::1\]):\d+$"


def _csv_env(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def _optional_env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None:
        return default
    stripped = value.strip()
    return stripped or None


def _cors_allow_origin_regex(origins: list[str]) -> str | None:
    if "BOOKFLOW_CORS_ALLOW_ORIGIN_REGEX" in os.environ:
        return _optional_env("BOOKFLOW_CORS_ALLOW_ORIGIN_REGEX")
    return None if origins else DEFAULT_CORS_ALLOW_ORIGIN_REGEX


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_env_file(env_path: str | Path | None = None) -> dict[str, str]:
    path = Path(env_path) if env_path is not None else project_root() / ".env"
    loaded: dict[str, str] = {}
    if not path.exists():
        return loaded
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if not key:
            continue
        loaded[key] = value
        os.environ.setdefault(key, value)
    return loaded


load_env_file()


class Settings(BaseModel):
    environment: str = os.getenv("BOOKFLOW_ENV", "development")
    database_url: str = os.getenv("BOOKFLOW_DATABASE_URL", f"sqlite:///{(project_root() / 'data' / 'bookflow.db').as_posix()}")
    app_name: str = "BookFlow Core"
    secret_key: str = os.getenv("BOOKFLOW_SECRET_KEY", "")
    cors_allow_origins: list[str] = _csv_env(os.getenv("BOOKFLOW_CORS_ALLOW_ORIGINS"))
    cors_allow_origin_regex: str | None = _cors_allow_origin_regex(cors_allow_origins)
    ai_engine_base_url: str | None = os.getenv("BOOKFLOW_AI_ENGINE_BASE_URL")
    ai_engine_api_key: str | None = os.getenv("BOOKFLOW_AI_ENGINE_API_KEY")
    ai_engine_name: str | None = os.getenv("BOOKFLOW_AI_ENGINE_NAME")
    smtp_host: str = os.getenv("BOOKFLOW_SMTP_HOST", "")
    smtp_port: int = int(os.getenv("BOOKFLOW_SMTP_PORT", "465"))
    smtp_user: str = os.getenv("BOOKFLOW_SMTP_USER", "")
    smtp_password: str = os.getenv("BOOKFLOW_SMTP_PASSWORD", "")
    smtp_from: str = os.getenv("BOOKFLOW_SMTP_FROM", "")
    debug_verification_code: bool = os.getenv("BOOKFLOW_DEBUG_VERIFICATION_CODE", "false").strip().lower() in {"1", "true", "yes", "on"}


settings = Settings()


def smtp_enabled() -> bool:
    return bool(settings.smtp_host and settings.smtp_user and settings.smtp_password)


def set_database_url(url: str) -> None:
    settings.database_url = url


def reload_settings(env_path: str | Path | None = None) -> Settings:
    load_env_file(env_path)
    settings.environment = os.getenv("BOOKFLOW_ENV", settings.environment)
    settings.database_url = os.getenv("BOOKFLOW_DATABASE_URL", settings.database_url)
    settings.secret_key = os.getenv("BOOKFLOW_SECRET_KEY", settings.secret_key)
    settings.cors_allow_origins = _csv_env(os.getenv("BOOKFLOW_CORS_ALLOW_ORIGINS"))
    settings.cors_allow_origin_regex = _cors_allow_origin_regex(settings.cors_allow_origins)
    settings.ai_engine_base_url = os.getenv("BOOKFLOW_AI_ENGINE_BASE_URL")
    settings.ai_engine_api_key = os.getenv("BOOKFLOW_AI_ENGINE_API_KEY")
    settings.ai_engine_name = os.getenv("BOOKFLOW_AI_ENGINE_NAME")
    settings.smtp_host = os.getenv("BOOKFLOW_SMTP_HOST", settings.smtp_host)
    settings.smtp_port = int(os.getenv("BOOKFLOW_SMTP_PORT", str(settings.smtp_port)))
    settings.smtp_user = os.getenv("BOOKFLOW_SMTP_USER", settings.smtp_user)
    settings.smtp_password = os.getenv("BOOKFLOW_SMTP_PASSWORD", settings.smtp_password)
    settings.smtp_from = os.getenv("BOOKFLOW_SMTP_FROM", settings.smtp_from)
    settings.debug_verification_code = os.getenv("BOOKFLOW_DEBUG_VERIFICATION_CODE", "false").strip().lower() in {"1", "true", "yes", "on"}
    return settings


def ai_engine_config(env_path: str | Path | None = None) -> dict[str, str | None]:
    load_env_file(env_path)
    return {
        "base_url": os.getenv("BOOKFLOW_AI_ENGINE_BASE_URL"),
        "api_key": os.getenv("BOOKFLOW_AI_ENGINE_API_KEY"),
        "model": os.getenv("BOOKFLOW_AI_ENGINE_NAME"),
    }

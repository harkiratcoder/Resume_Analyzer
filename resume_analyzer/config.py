"""Centralized configuration for the AI Resume Analyzer."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_MAX_UPLOAD_MB = 10
DEFAULT_REQUEST_TIMEOUT_SECONDS = 60
DEFAULT_MIN_RESUME_CHARS = 80
DEFAULT_MIN_JD_CHARS = 40


def _read_streamlit_secrets() -> Mapping[str, object]:
    """Read Streamlit secrets safely when running inside or outside Streamlit."""
    try:
        import streamlit as st
        from streamlit.errors import StreamlitAPIException
    except ImportError:
        return {}

    try:
        secrets = getattr(st, "secrets", None)
        if secrets is not None:
            return dict(secrets)
    except (StreamlitAPIException, FileNotFoundError, RuntimeError, AttributeError, TypeError):
        return {}
    return {}


def _get_setting(
    key: str,
    default: str,
    secrets: Mapping[str, object] | None = None,
) -> str:
    """Resolve a setting from environment variables first, then Streamlit secrets."""
    env_val = os.getenv(key)
    if env_val is not None and env_val.strip():
        return env_val.strip()
    if secrets and key in secrets:
        secret_val = str(secrets[key]).strip()
        if secret_val:
            return secret_val
    return default


def _parse_positive_int(raw: str, fallback: int) -> int:
    try:
        value = int(raw)
        return value if value > 0 else fallback
    except (TypeError, ValueError):
        return fallback


@dataclass(frozen=True)
class AppConfig:
    """Application configuration loaded from environment or Streamlit secrets."""

    gemini_api_key: str
    gemini_model: str
    max_upload_mb: int
    request_timeout_seconds: int
    min_resume_chars: int = DEFAULT_MIN_RESUME_CHARS
    min_jd_chars: int = DEFAULT_MIN_JD_CHARS

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def has_api_key(self) -> bool:
        key = self.gemini_api_key.strip()
        return bool(key) and key.lower() not in {"replace_me", "your_api_key_here"}


def load_config(env_path: Path | None = None) -> AppConfig:
    """Load configuration from `.env` (if present), environment variables, and Streamlit secrets."""
    if env_path is not None:
        load_dotenv(dotenv_path=env_path, override=False)
    else:
        load_dotenv(override=False)

    secrets = _read_streamlit_secrets()

    api_key = _get_setting("GEMINI_API_KEY", "", secrets)
    model = _get_setting("GEMINI_MODEL", DEFAULT_GEMINI_MODEL, secrets)
    max_upload_mb = _parse_positive_int(
        _get_setting("MAX_UPLOAD_MB", str(DEFAULT_MAX_UPLOAD_MB), secrets),
        DEFAULT_MAX_UPLOAD_MB,
    )
    timeout_seconds = _parse_positive_int(
        _get_setting(
            "REQUEST_TIMEOUT_SECONDS",
            str(DEFAULT_REQUEST_TIMEOUT_SECONDS),
            secrets,
        ),
        DEFAULT_REQUEST_TIMEOUT_SECONDS,
    )

    return AppConfig(
        gemini_api_key=api_key,
        gemini_model=model,
        max_upload_mb=max_upload_mb,
        request_timeout_seconds=timeout_seconds,
    )

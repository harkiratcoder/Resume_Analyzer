"""LLM provider abstraction and Google Gemini implementation using google-genai."""

from __future__ import annotations

import json
import time
from typing import Protocol

from pydantic import ValidationError

from resume_analyzer.schemas import ResumeAnalysisLLMResponse


class LLMProviderError(RuntimeError):
    """Safe, user-facing error raised when the LLM provider fails."""


class LLMClient(Protocol):
    """Provider-agnostic interface for structured resume analysis."""

    def analyze_structured(
        self,
        system_instruction: str,
        user_prompt: str,
    ) -> ResumeAnalysisLLMResponse:
        """Send prompts and return a validated ResumeAnalysisLLMResponse."""


def _classify_provider_exception(exc: Exception) -> tuple[str, bool]:
    """Map raw SDK/network exceptions to a safe user-facing message and retryable flag."""
    message = str(exc)
    lower = message.lower()

    if any(tok in lower for tok in ("api_key_invalid", "api key not valid", "invalid api key", "unauthorized", "401", "403", "permission_denied")):
        return (
            "Authentication with the Gemini API failed. Please check that GEMINI_API_KEY is valid and active.",
            False,
        )
    if any(tok in lower for tok in ("429", "rate limit", "quota", "resource_exhausted")):
        return (
            "Gemini API rate limit or quota was reached. Please wait a moment and try again.",
            True,
        )
    if any(
        tok in lower
        for tok in ("503", "504", "high demand", "timeout", "timed out", "deadline", "unavailable", "connection")
    ):
        return (
            "The Gemini service is temporarily experiencing high demand or timed out. Please try again in a moment.",
            True,
        )
    if any(tok in lower for tok in ("404", "not found", "is not supported", "unsupported")):
        return (
            "The configured GEMINI_MODEL is unavailable or unsupported. Check GEMINI_MODEL in your .env or Streamlit secrets.",
            False,
        )
    return (
        "The AI provider returned an unexpected error while analyzing the resume. Please try again.",
        False,
    )


class GeminiClient:
    """Google Gemini provider client using the official `google-genai` SDK."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout_seconds: int = 60,
        max_retries: int = 2,
    ) -> None:
        if not api_key or not api_key.strip():
            raise LLMProviderError(
                "GEMINI_API_KEY is not configured. Add it to .env or Streamlit secrets, or enable Demo Mode."
            )
        if not model or not model.strip():
            raise LLMProviderError(
                "GEMINI_MODEL is not configured. Set GEMINI_MODEL in .env or Streamlit secrets."
            )
        self._api_key = api_key.strip()
        self._model = model.strip()
        self._timeout_seconds = max(5, int(timeout_seconds))
        self._max_retries = max(0, int(max_retries))

    def _create_sdk_client(self):
        from google import genai
        from google.genai import types

        timeout_ms = self._timeout_seconds * 1000
        return genai.Client(
            api_key=self._api_key,
            http_options=types.HttpOptions(timeout=timeout_ms),
        )

    def analyze_structured(
        self,
        system_instruction: str,
        user_prompt: str,
    ) -> ResumeAnalysisLLMResponse:
        from google.genai import types

        client = self._create_sdk_client()
        last_error: str = "Unable to complete analysis."

        for attempt in range(self._max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=self._model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=ResumeAnalysisLLMResponse,
                        temperature=0.2,
                    ),
                )

                parsed = getattr(response, "parsed", None)
                if isinstance(parsed, ResumeAnalysisLLMResponse):
                    return parsed
                if parsed is not None:
                    return ResumeAnalysisLLMResponse.model_validate(parsed)

                raw_text = getattr(response, "text", None)
                if not raw_text:
                    raise ValueError("Empty response returned by the model.")
                data = json.loads(raw_text)
                return ResumeAnalysisLLMResponse.model_validate(data)

            except (ValidationError, json.JSONDecodeError, ValueError) as exc:
                last_error = (
                    "The AI model returned an invalid or incomplete structured response."
                )
                if attempt < self._max_retries:
                    time.sleep(0.5 * (attempt + 1))
                    continue
                raise LLMProviderError(
                    f"{last_error} Please try again."
                ) from exc
            except Exception as exc:
                safe_msg, retryable = _classify_provider_exception(exc)
                last_error = safe_msg
                if retryable and attempt < self._max_retries:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise LLMProviderError(safe_msg) from exc

        raise LLMProviderError(last_error)

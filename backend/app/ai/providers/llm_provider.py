import json
from typing import Any

import httpx
from fastapi import status

from app.ai.providers.base import LLMProvider, LLMProviderError, LLMResponse
from app.config.settings import Settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger

logger = get_logger(__name__)

SUPPORTED_LLM_PROVIDERS: frozenset[str] = frozenset(
    {"openai", "openai_compatible", "anthropic", "gemini", "ollama"}
)


class ConfiguredHTTPLLMProvider(LLMProvider):
    """Provider-independent async REST client for OpenAI, Anthropic, Gemini, and OpenAI-compatible endpoints."""

    def __init__(self, settings: Settings) -> None:
        self._provider = settings.LLM_PROVIDER.strip().lower()
        self._api_key = settings.LLM_API_KEY.strip()
        self._model = settings.LLM_MODEL.strip()
        self._base_url = settings.LLM_BASE_URL.strip().rstrip("/")
        self._timeout = float(settings.LLM_TIMEOUT_SECONDS)

        if self._provider not in SUPPORTED_LLM_PROVIDERS:
            raise ConfigurationError(
                f"Unsupported LLM_PROVIDER '{self._provider}'. Supported providers: {', '.join(sorted(SUPPORTED_LLM_PROVIDERS))}."
            )
        if self._provider != "ollama" and not self._api_key:
            raise ConfigurationError(
                "LLM_API_KEY is not configured. Set LLM_PROVIDER, LLM_API_KEY, and LLM_MODEL on the backend."
            )
        if not self._model:
            raise ConfigurationError("LLM_MODEL must be configured.")

    @property
    def provider_name(self) -> str:
        return self._provider

    @property
    def model_name(self) -> str:
        return self._model

    def _sanitize_error(self, message: str) -> str:
        if self._api_key:
            return message.replace(self._api_key, "***")
        return message

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 1200,
        json_mode: bool = False,
    ) -> LLMResponse:
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                if self._provider in ("openai", "openai_compatible", "ollama"):
                    return await self._call_openai_compatible(
                        client,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        json_mode=json_mode,
                    )
                if self._provider == "anthropic":
                    return await self._call_anthropic(
                        client,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )
                return await self._call_gemini(
                    client,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    json_mode=json_mode,
                )
        except LLMProviderError:
            raise
        except httpx.TimeoutException as exc:
            logger.error("LLM request timed out (%s/%s): %s", self._provider, self._model, exc)
            raise LLMProviderError(
                f"LLM provider request timed out after {self._timeout:.0f}s.",
                code="LLM_TIMEOUT",
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            ) from exc
        except httpx.HTTPError as exc:
            detail = self._sanitize_error(str(exc))
            logger.error("LLM transport error (%s): %s", self._provider, detail)
            raise LLMProviderError(
                f"Failed to reach LLM provider '{self._provider}': {detail}",
                code="LLM_CONNECTION_ERROR",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            ) from exc

    async def _call_openai_compatible(
        self,
        client: httpx.AsyncClient,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
        json_mode: bool,
    ) -> LLMResponse:
        default_base = (
            "http://127.0.0.1:11434/v1"
            if self._provider == "ollama"
            else "https://api.openai.com/v1"
        )
        base = self._base_url or default_base
        endpoint = f"{base}/chat/completions"
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        body: dict[str, Any] = {
            "model": self._model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        response = await client.post(endpoint, headers=headers, json=body)
        if response.status_code in (401, 403):
            raise LLMProviderError(
                f"LLM provider rejected API credentials for '{self._provider}'.",
                code="LLM_AUTH_FAILED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )
        if response.status_code == 429:
            raise LLMProviderError(
                f"LLM provider '{self._provider}' rate limit reached.",
                code="LLM_RATE_LIMITED",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        if response.status_code >= 400:
            detail = self._sanitize_error(response.text[:300])
            raise LLMProviderError(
                f"LLM provider returned HTTP {response.status_code}: {detail}",
                code="LLM_PROVIDER_ERROR",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )

        data = response.json()
        choices = data.get("choices") or []
        content = ""
        if choices:
            content = str((choices[0].get("message") or {}).get("content") or "").strip()
        if not content:
            raise LLMProviderError("LLM provider returned an empty completion.")
        return LLMResponse(
            content=content,
            model=str(data.get("model") or self._model),
            provider=self._provider,
            usage=data.get("usage"),
            raw=None,
        )

    async def _call_anthropic(
        self,
        client: httpx.AsyncClient,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        base = self._base_url or "https://api.anthropic.com/v1"
        endpoint = f"{base}/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self._api_key,
            "anthropic-version": "2023-06-01",
        }
        body = {
            "model": self._model,
            "system": system_prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        response = await client.post(endpoint, headers=headers, json=body)
        if response.status_code in (401, 403):
            raise LLMProviderError(
                "Anthropic rejected API credentials.",
                code="LLM_AUTH_FAILED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )
        if response.status_code >= 400:
            detail = self._sanitize_error(response.text[:300])
            raise LLMProviderError(f"Anthropic error HTTP {response.status_code}: {detail}")

        data = response.json()
        blocks = data.get("content") or []
        text = "".join(str(b.get("text") or "") for b in blocks if b.get("type") == "text").strip()
        if not text:
            raise LLMProviderError("Anthropic returned an empty completion.")
        return LLMResponse(
            content=text,
            model=str(data.get("model") or self._model),
            provider="anthropic",
            usage=data.get("usage"),
            raw=None,
        )

    async def _call_gemini(
        self,
        client: httpx.AsyncClient,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
        json_mode: bool,
    ) -> LLMResponse:
        base = self._base_url or "https://generativelanguage.googleapis.com/v1beta"
        endpoint = f"{base}/models/{self._model}:generateContent"
        generation_config: dict[str, Any] = {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        }
        if json_mode:
            generation_config["responseMimeType"] = "application/json"

        body = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        response = await client.post(
            endpoint,
            headers={"Content-Type": "application/json", "x-goog-api-key": self._api_key},
            json=body,
        )
        if response.status_code in (401, 403):
            raise LLMProviderError(
                "Gemini rejected API credentials.",
                code="LLM_AUTH_FAILED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )
        if response.status_code >= 400:
            detail = self._sanitize_error(response.text[:300])
            raise LLMProviderError(f"Gemini error HTTP {response.status_code}: {detail}")

        data = response.json()
        candidates = data.get("candidates") or []
        parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
        text = "".join(str(p.get("text") or "") for p in parts).strip()
        if not text:
            raise LLMProviderError("Gemini returned an empty completion.")
        return LLMResponse(
            content=text,
            model=self._model,
            provider="gemini",
            usage=data.get("usageMetadata"),
            raw=None,
        )


def build_llm_provider(settings: Settings) -> LLMProvider:
    """Instantiate configured LLM provider or raise ConfigurationError transparently."""
    if not settings.LLM_PROVIDER.strip():
        raise ConfigurationError(
            "AI LLM provider is not configured. Set LLM_PROVIDER, LLM_API_KEY, and LLM_MODEL on the backend."
        )
    return ConfiguredHTTPLLMProvider(settings)


def extract_json_object(raw_text: str) -> dict[str, Any] | None:
    """Safely parse a JSON object from LLM text, stripping optional Markdown fences."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            cleaned = "\n".join(lines[1:-1]).strip()
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except json.JSONDecodeError:
                return None
        return None

import os
import time
from typing import Any

import httpx

from evalkit.models.base import BaseLLMClient
from evalkit.types import GenerationMetadata, GenerationResponse, PricingConfig


class GeminiClient(BaseLLMClient):
    def __init__(
        self,
        model: str,
        extra_params: dict[str, Any] | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        super().__init__("gemini", model, extra_params, pricing)
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required for provider 'gemini'.")

    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        params = {**self.extra_params, **kwargs}
        generation_config = {
            key: params.pop(key)
            for key in ("temperature", "max_output_tokens", "top_p", "top_k")
            if key in params
        }
        if "max_output_tokens" in generation_config:
            generation_config["maxOutputTokens"] = generation_config.pop("max_output_tokens")
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            **({"generationConfig": generation_config} if generation_config else {}),
        }
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        started = time.perf_counter()
        with httpx.Client(timeout=60) as client:
            try:
                response = client.post(url, params={"key": self.api_key}, json=payload)
                response.raise_for_status()
                data = response.json()
                text = _extract_text(data)
            except httpx.HTTPStatusError as exc:
                raise ValueError(f"Gemini request failed: {exc.response.status_code}") from exc
            except (TypeError, ValueError) as exc:
                message = "Gemini response did not match expected generateContent format"
                raise ValueError(message) from exc
        usage = data.get("usageMetadata") or {}
        input_tokens = usage.get("promptTokenCount")
        output_tokens = usage.get("candidatesTokenCount")
        return GenerationResponse(
            text=text,
            metadata=GenerationMetadata(
                provider=self.provider,
                model=self.model,
                latency_ms=(time.perf_counter() - started) * 1000,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=usage.get("totalTokenCount"),
                estimated_cost=self.estimate_cost(input_tokens, output_tokens),
                currency=self.pricing.currency if self.pricing else "USD",
                raw={"usageMetadata": usage},
            ),
        )


def _extract_text(data: dict[str, Any]) -> str:
    parts = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [])
    )
    return "".join(part.get("text", "") for part in parts)

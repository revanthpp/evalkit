import os
import time
from typing import Any

import httpx

from evalkit.models.base import BaseLLMClient
from evalkit.types import GenerationMetadata, GenerationResponse, PricingConfig


class AnthropicClient(BaseLLMClient):
    def __init__(
        self,
        model: str,
        extra_params: dict[str, Any] | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        super().__init__("anthropic", model, extra_params, pricing)
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is required for provider 'anthropic'.")

    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        params = {**self.extra_params, **kwargs}
        payload = {
            "model": self.model,
            "max_tokens": params.pop("max_tokens", 1024),
            "messages": [{"role": "user", "content": prompt}],
            **params,
        }
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        started = time.perf_counter()
        with httpx.Client(timeout=60) as client:
            try:
                response = client.post(
                    "https://api.anthropic.com/v1/messages", headers=headers, json=payload
                )
                response.raise_for_status()
                data = response.json()
                text = "".join(
                    part.get("text", "")
                    for part in data.get("content", [])
                    if part.get("type") == "text"
                )
            except httpx.HTTPStatusError as exc:
                raise ValueError(f"Anthropic request failed: {exc.response.status_code}") from exc
            except (TypeError, ValueError) as exc:
                message = "Anthropic response did not match expected Messages format"
                raise ValueError(message) from exc
        usage = data.get("usage") or {}
        input_tokens = usage.get("input_tokens")
        output_tokens = usage.get("output_tokens")
        total_tokens = (
            input_tokens + output_tokens if None not in (input_tokens, output_tokens) else None
        )
        return GenerationResponse(
            text=text,
            metadata=GenerationMetadata(
                provider=self.provider,
                model=self.model,
                latency_ms=(time.perf_counter() - started) * 1000,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=self.estimate_cost(input_tokens, output_tokens),
                currency=self.pricing.currency if self.pricing else "USD",
                raw={k: data.get(k) for k in ("id", "type", "role", "model", "usage")},
            ),
        )

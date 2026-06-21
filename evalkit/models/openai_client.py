import os
import time
from typing import Any

import httpx

from evalkit.models.base import BaseLLMClient
from evalkit.types import GenerationMetadata, GenerationResponse, PricingConfig


class OpenAIClient(BaseLLMClient):
    def __init__(
        self,
        model: str,
        extra_params: dict[str, Any] | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        super().__init__("openai", model, extra_params, pricing)
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for provider 'openai'.")

    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a precise assistant under evaluation."},
                {"role": "user", "content": prompt},
            ],
            **self.extra_params,
            **kwargs,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        started = time.perf_counter()
        with httpx.Client(timeout=60) as client:
            try:
                response = client.post(
                    "https://api.openai.com/v1/chat/completions", headers=headers, json=payload
                )
                response.raise_for_status()
                data = response.json()
                text = data["choices"][0]["message"].get("content") or ""
            except httpx.HTTPStatusError as exc:
                raise ValueError(f"OpenAI request failed: {exc.response.status_code}") from exc
            except (KeyError, IndexError, TypeError, ValueError) as exc:
                raise ValueError("OpenAI response did not match expected chat format") from exc

        usage = data.get("usage") or {}
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        return GenerationResponse(
            text=text,
            metadata=GenerationMetadata(
                provider=self.provider,
                model=self.model,
                latency_ms=(time.perf_counter() - started) * 1000,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=usage.get("total_tokens"),
                estimated_cost=self.estimate_cost(input_tokens, output_tokens),
                currency=self.pricing.currency if self.pricing else "USD",
                raw={k: data.get(k) for k in ("id", "object", "created", "usage")},
            ),
        )

import os
import time
from typing import Any

import httpx

from evalkit.models.base import BaseLLMClient
from evalkit.types import GenerationMetadata, GenerationResponse, PricingConfig


class OllamaClient(BaseLLMClient):
    def __init__(
        self,
        model: str,
        extra_params: dict[str, Any] | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        super().__init__("ollama", model, extra_params, pricing)
        self.base_url = self.extra_params.get("base_url") or os.getenv(
            "OLLAMA_BASE_URL", "http://localhost:11434"
        )

    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        options = {
            key: value
            for key, value in {**self.extra_params, **kwargs}.items()
            if key != "base_url"
        }
        payload = {"model": self.model, "prompt": prompt, "stream": False, "options": options}
        started = time.perf_counter()
        with httpx.Client(timeout=120) as client:
            try:
                response = client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
            except httpx.ConnectError as exc:
                raise ValueError(f"Ollama is not reachable at {self.base_url}") from exc
            except httpx.HTTPError as exc:
                raise ValueError(f"Ollama request failed: {exc}") from exc
            except ValueError as exc:
                raise ValueError("Ollama response was not valid JSON") from exc
        input_tokens = data.get("prompt_eval_count")
        output_tokens = data.get("eval_count")
        total_tokens = (
            input_tokens + output_tokens
            if input_tokens is not None and output_tokens is not None
            else None
        )
        return GenerationResponse(
            text=data.get("response", ""),
            metadata=GenerationMetadata(
                provider=self.provider,
                model=self.model,
                latency_ms=(time.perf_counter() - started) * 1000,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=self.estimate_cost(input_tokens, output_tokens) or 0.0,
                currency=self.pricing.currency if self.pricing else "USD",
                raw={
                    key: data.get(key)
                    for key in ("total_duration", "load_duration", "eval_duration")
                },
            ),
        )

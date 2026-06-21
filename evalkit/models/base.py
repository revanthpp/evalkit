from abc import ABC, abstractmethod
from typing import Any

from evalkit.types import GenerationResponse, PricingConfig


class BaseLLMClient(ABC):
    def __init__(
        self,
        provider: str,
        model: str,
        extra_params: dict[str, Any] | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        self.provider = provider
        self.model = model
        self.extra_params = extra_params or {}
        self.pricing = pricing

    def estimate_cost(self, input_tokens: int | None, output_tokens: int | None) -> float | None:
        if not self.pricing or input_tokens is None or output_tokens is None:
            return None
        return (
            input_tokens / 1_000_000 * self.pricing.input_per_1m_tokens
            + output_tokens / 1_000_000 * self.pricing.output_per_1m_tokens
        )

    @abstractmethod
    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        """Return a model response for a prompt."""

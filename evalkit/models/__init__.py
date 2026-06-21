"""Model provider clients."""

from evalkit.models.anthropic_client import AnthropicClient
from evalkit.models.gemini_client import GeminiClient
from evalkit.models.ollama_client import OllamaClient
from evalkit.models.openai_client import OpenAIClient
from evalkit.types import ModelTarget

SUPPORTED_PROVIDERS = ("openai", "anthropic", "gemini", "ollama")


def build_client(target: ModelTarget):
    if target.provider == "openai":
        return OpenAIClient(target.model, target.extra_params, target.pricing)
    if target.provider == "anthropic":
        return AnthropicClient(target.model, target.extra_params, target.pricing)
    if target.provider == "gemini":
        return GeminiClient(target.model, target.extra_params, target.pricing)
    if target.provider == "ollama":
        return OllamaClient(target.model, target.extra_params, target.pricing)
    supported = ", ".join(SUPPORTED_PROVIDERS)
    raise ValueError(f"Unsupported provider '{target.provider}'. Supported providers: {supported}")

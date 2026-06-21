from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs: object) -> str:
        """Return a model response for a prompt."""

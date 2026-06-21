import os
from typing import Any

import httpx

from evalkit.models.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    def __init__(self, model: str, extra_params: dict[str, Any] | None = None) -> None:
        self.model = model
        self.extra_params = extra_params or {}
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for provider 'openai'.")

    def generate(self, prompt: str, **kwargs: object) -> str:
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
        with httpx.Client(timeout=60) as client:
            response = client.post(
                "https://api.openai.com/v1/chat/completions", headers=headers, json=payload
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"] or ""

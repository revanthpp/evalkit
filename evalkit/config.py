from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class EvalConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    description: str | None = None
    model: str
    provider: str
    metrics: list[str]
    testcases_path: str
    output_dir: str
    max_concurrency: int = 1
    extra_params: dict[str, Any] = Field(default_factory=dict)

    @field_validator("metrics")
    @classmethod
    def require_metrics(cls, metrics: list[str]) -> list[str]:
        if not metrics:
            raise ValueError("metrics must include at least one metric name")
        return metrics

    @field_validator("max_concurrency")
    @classmethod
    def require_positive_concurrency(cls, value: int) -> int:
        if value < 1:
            raise ValueError("max_concurrency must be >= 1")
        return value


def load_eval_config(path: str | Path) -> EvalConfig:
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text()) or {}
        if not isinstance(data, dict):
            raise ValueError("YAML root must be an object")
        return EvalConfig.model_validate(data)
    except FileNotFoundError as exc:
        raise ValueError(f"Config file not found: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML in {path}: {exc}") from exc
    except ValidationError as exc:
        raise ValueError(f"Invalid eval config {path}:\n{exc}") from exc

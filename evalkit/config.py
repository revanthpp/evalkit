from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from evalkit.types import ModelTarget


class EvalConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    description: str | None = None
    model: str | None = None
    provider: str | None = None
    metrics: list[str]
    testcases_path: str
    output_dir: str
    max_concurrency: int = 1
    extra_params: dict[str, Any] = Field(default_factory=dict)
    targets: list[ModelTarget] | None = None
    comparison_metric: str | None = None
    report_top_n: int = 5
    rag_mode: bool = False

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

    @field_validator("report_top_n")
    @classmethod
    def require_positive_report_count(cls, value: int) -> int:
        if value < 1:
            raise ValueError("report_top_n must be >= 1")
        return value

    @model_validator(mode="after")
    def require_targets_or_legacy_model(self) -> "EvalConfig":
        if not self.targets and (not self.provider or not self.model):
            raise ValueError("Provide either targets or legacy provider/model fields")
        return self

    def resolved_targets(self) -> list[ModelTarget]:
        if self.targets:
            return self.targets
        if self.provider and self.model:
            return [
                ModelTarget(
                    provider=self.provider,
                    model=self.model,
                    extra_params=self.extra_params,
                )
            ]
        raise ValueError("Provide either targets or legacy provider/model fields")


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

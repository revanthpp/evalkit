from datetime import datetime
from typing import Any, ClassVar

from pydantic import BaseModel, Field


class TestCase(BaseModel):
    __test__: ClassVar[bool] = False

    id: str
    input: str
    expected_output: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvalResult(BaseModel):
    testcase_id: str
    input: str
    expected_output: str | None
    model_output: str
    metrics: dict[str, float]
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class EvalSummary(BaseModel):
    config_name: str
    model: str
    provider: str
    metrics_aggregate: dict[str, float]
    num_cases: int
    started_at: datetime
    finished_at: datetime

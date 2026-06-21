from datetime import datetime
from typing import Any, ClassVar

from pydantic import BaseModel, Field


class TestCase(BaseModel):
    __test__: ClassVar[bool] = False

    id: str
    input: str
    expected_output: str | None = None
    contexts: list[str] = Field(default_factory=list)
    expected_contexts: list[str] = Field(default_factory=list)
    reference_answer: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class PricingConfig(BaseModel):
    input_per_1m_tokens: float = 0.0
    output_per_1m_tokens: float = 0.0
    currency: str = "USD"


class ModelTarget(BaseModel):
    name: str | None = None
    provider: str
    model: str
    extra_params: dict[str, Any] = Field(default_factory=dict)
    pricing: PricingConfig | None = None


class GenerationMetadata(BaseModel):
    provider: str
    model: str
    latency_ms: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    estimated_cost: float | None = None
    currency: str = "USD"
    raw: dict[str, Any] = Field(default_factory=dict)


class GenerationResponse(BaseModel):
    text: str
    metadata: GenerationMetadata


class EvalResult(BaseModel):
    testcase_id: str
    input: str
    expected_output: str | None
    provider: str
    model: str
    target_name: str | None
    model_output: str
    metrics: dict[str, float]
    generation_metadata: GenerationMetadata
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class EvalSummary(BaseModel):
    config_name: str
    model: str
    provider: str
    target_name: str | None = None
    metrics_aggregate: dict[str, float]
    num_cases: int
    started_at: datetime
    finished_at: datetime
    total_latency_ms: float | None = None
    avg_latency_ms: float | None = None
    total_input_tokens: int | None = None
    total_output_tokens: int | None = None
    total_tokens: int | None = None
    estimated_cost: float | None = None
    currency: str = "USD"


class ComparisonSummary(BaseModel):
    config_name: str
    num_cases: int
    started_at: datetime
    finished_at: datetime
    target_summaries: list[EvalSummary]
    ranking_metric: str | None = None

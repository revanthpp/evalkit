from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from evalkit.config import EvalConfig
from evalkit.data.loader import load_testcases
from evalkit.metrics.registry import get_metric
from evalkit.models.base import BaseLLMClient
from evalkit.models.openai_client import OpenAIClient
from evalkit.reporting.markdown_report import render_markdown_report
from evalkit.types import EvalResult, EvalSummary, TestCase


def build_client(config: EvalConfig) -> BaseLLMClient:
    if config.provider == "openai":
        return OpenAIClient(config.model, config.extra_params)
    raise ValueError(f"Unsupported provider '{config.provider}'.")


def run_eval(config: EvalConfig, dry_run: bool = False) -> tuple[list[EvalResult], EvalSummary]:
    """Month-1 runs sequentially; max_concurrency is reserved for future parallel execution."""
    started_at = datetime.now(UTC)
    testcases = load_testcases(config.testcases_path)
    metrics = [get_metric(m) for m in config.metrics]
    client = None if dry_run else build_client(config)
    results = [
        _score_case(case, "" if dry_run else client.generate(case.input), config.metrics, metrics)
        for case in testcases
    ]
    summary = EvalSummary(
        config_name=config.name,
        model=config.model,
        provider=config.provider,
        metrics_aggregate=_aggregate(results, config.metrics),
        num_cases=len(results),
        started_at=started_at,
        finished_at=datetime.now(UTC),
    )
    return results, summary


def save_outputs(config: EvalConfig, results: list[EvalResult], summary: EvalSummary) -> Path:
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results.jsonl").write_text(
        "\n".join(r.model_dump_json() for r in results) + ("\n" if results else "")
    )
    (output_dir / "summary.json").write_text(summary.model_dump_json(indent=2) + "\n")
    (output_dir / "report.md").write_text(
        render_markdown_report(results, summary, config.description)
    )
    return output_dir


def _score_case(
    testcase: TestCase,
    model_output: str,
    metric_names: list[str],
    metric_fns: list[Callable[[TestCase, str], float]],
) -> EvalResult:
    return EvalResult(
        testcase_id=testcase.id,
        input=testcase.input,
        expected_output=testcase.expected_output,
        model_output=model_output,
        metrics={
            name: fn(testcase, model_output)
            for name, fn in zip(metric_names, metric_fns, strict=True)
        },
        raw_metadata=testcase.metadata,
    )


def _aggregate(results: list[EvalResult], metric_names: list[str]) -> dict[str, float]:
    if not results:
        return dict.fromkeys(metric_names, 0.0)
    return {
        name: sum(result.metrics[name] for result in results) / len(results)
        for name in metric_names
    }

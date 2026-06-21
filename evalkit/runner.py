import csv
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from evalkit.config import EvalConfig
from evalkit.data.loader import load_testcases
from evalkit.metrics.registry import get_metric
from evalkit.models import build_client
from evalkit.types import (
    ComparisonSummary,
    EvalResult,
    EvalSummary,
    GenerationMetadata,
    GenerationResponse,
    ModelTarget,
    TestCase,
)


def run_eval(
    config: EvalConfig, dry_run: bool = False
) -> tuple[list[EvalResult], ComparisonSummary]:
    """Run targets sequentially; max_concurrency is reserved for bounded async execution."""
    started_at = datetime.now(UTC)
    testcases = load_testcases(config.testcases_path)
    metric_fns = [get_metric(metric) for metric in config.metrics]
    results, summaries = [], []
    for target in config.resolved_targets():
        target_results = _run_target(config, target, testcases, metric_fns, dry_run)
        results.extend(target_results)
        summaries.append(_summarize_target(config, target, target_results, started_at))
    summary = ComparisonSummary(
        config_name=config.name,
        num_cases=len(testcases),
        started_at=started_at,
        finished_at=datetime.now(UTC),
        target_summaries=summaries,
        ranking_metric=config.comparison_metric,
    )
    return results, summary


def save_outputs(
    config: EvalConfig, results: list[EvalResult], summary: ComparisonSummary
) -> Path:
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results.jsonl").write_text(
        "\n".join(result.model_dump_json() for result in results) + ("\n" if results else "")
    )
    (output_dir / "summary.json").write_text(summary.model_dump_json(indent=2) + "\n")
    _write_comparison_csv(output_dir / "comparison.csv", summary)

    from evalkit.reporting.markdown_report import render_markdown_report

    (output_dir / "report.md").write_text(render_markdown_report(results, summary, config))
    return output_dir


def _run_target(
    config: EvalConfig,
    target: ModelTarget,
    testcases: list[TestCase],
    metric_fns: list[Callable[[TestCase, str], float]],
    dry_run: bool,
) -> list[EvalResult]:
    client = None if dry_run else build_client(target)
    return [
        _score_case(
            target,
            case,
            _dry_response(target) if dry_run else client.generate(case.input),
            config.metrics,
            metric_fns,
        )
        for case in testcases
    ]


def _score_case(
    target: ModelTarget,
    testcase: TestCase,
    response: GenerationResponse,
    metric_names: list[str],
    metric_fns: list[Callable[[TestCase, str], float]],
) -> EvalResult:
    return EvalResult(
        testcase_id=testcase.id,
        input=testcase.input,
        expected_output=testcase.expected_output,
        provider=target.provider,
        model=target.model,
        target_name=target.name,
        model_output=response.text,
        metrics={
            name: fn(testcase, response.text)
            for name, fn in zip(metric_names, metric_fns, strict=True)
        },
        generation_metadata=response.metadata,
        raw_metadata=testcase.metadata,
    )


def _dry_response(target: ModelTarget) -> GenerationResponse:
    return GenerationResponse(
        text="",
        metadata=GenerationMetadata(
            provider=target.provider,
            model=target.model,
            latency_ms=0.0,
            currency=target.pricing.currency if target.pricing else "USD",
        ),
    )


def _summarize_target(
    config: EvalConfig,
    target: ModelTarget,
    results: list[EvalResult],
    started_at: datetime,
) -> EvalSummary:
    latencies = [result.generation_metadata.latency_ms for result in results]
    input_tokens = _sum_optional(result.generation_metadata.input_tokens for result in results)
    output_tokens = _sum_optional(result.generation_metadata.output_tokens for result in results)
    total_tokens = _sum_optional(result.generation_metadata.total_tokens for result in results)
    costs = [
        result.generation_metadata.estimated_cost
        for result in results
        if result.generation_metadata.estimated_cost is not None
    ]
    return EvalSummary(
        config_name=config.name,
        model=target.model,
        provider=target.provider,
        target_name=target.name,
        metrics_aggregate=_aggregate(results, config.metrics),
        num_cases=len(results),
        started_at=started_at,
        finished_at=datetime.now(UTC),
        total_latency_ms=sum(latencies),
        avg_latency_ms=sum(latencies) / len(latencies) if latencies else None,
        total_input_tokens=input_tokens,
        total_output_tokens=output_tokens,
        total_tokens=total_tokens,
        estimated_cost=sum(costs) if costs else None,
        currency=target.pricing.currency if target.pricing else "USD",
    )


def _aggregate(results: list[EvalResult], metric_names: list[str]) -> dict[str, float]:
    if not results:
        return dict.fromkeys(metric_names, 0.0)
    return {
        name: sum(result.metrics[name] for result in results) / len(results)
        for name in metric_names
    }


def _sum_optional(values) -> int | None:
    present = [value for value in values if value is not None]
    return sum(present) if present else None


def _write_comparison_csv(path: Path, summary: ComparisonSummary) -> None:
    metric_names = sorted(
        {
            metric
            for target_summary in summary.target_summaries
            for metric in target_summary.metrics_aggregate
        }
    )
    columns = [
        "target_name",
        "provider",
        "model",
        "num_cases",
        *metric_names,
        "avg_latency_ms",
        "total_tokens",
        "estimated_cost",
    ]
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for target_summary in summary.target_summaries:
            row = {
                "target_name": target_summary.target_name or "",
                "provider": target_summary.provider,
                "model": target_summary.model,
                "num_cases": target_summary.num_cases,
                "avg_latency_ms": target_summary.avg_latency_ms,
                "total_tokens": target_summary.total_tokens,
                "estimated_cost": target_summary.estimated_cost,
            }
            row.update(target_summary.metrics_aggregate)
            writer.writerow(row)

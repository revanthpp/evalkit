from collections import defaultdict

from evalkit.config import EvalConfig
from evalkit.types import ComparisonSummary, EvalResult, EvalSummary


def render_markdown_report(
    results: list[EvalResult], summary: ComparisonSummary, config: EvalConfig
) -> str:
    lines = [
        f"# {summary.config_name}",
        "",
        config.description or "No description provided.",
        "",
        f"- Test cases: `{summary.num_cases}`",
        f"- Targets: `{len(summary.target_summaries)}`",
        f"- Started: `{summary.started_at.isoformat()}`",
        f"- Finished: `{summary.finished_at.isoformat()}`",
        "",
        "## Model Comparison",
        "",
        _comparison_table(summary.target_summaries),
        "",
        _ranking(summary),
        "",
        "## Target Details",
        "",
    ]
    for target_summary in summary.target_summaries:
        lines.extend(_target_detail(target_summary))
    if config.rag_mode or _has_rag_fields(results):
        lines.extend(_rag_section(config))
    lines.extend(["## Sample Cases", ""])
    lines.extend(_sample_cases(results, config.report_top_n))
    lines.extend(
        [
            "",
            "## Cost Notes",
            "",
            "Cost values are estimates only and are calculated from pricing supplied in config.",
        ]
    )
    return "\n".join(lines)


def _comparison_table(summaries: list[EvalSummary]) -> str:
    metric_names = sorted({metric for s in summaries for metric in s.metrics_aggregate})
    headers = [
        "Target",
        "Provider",
        "Model",
        *metric_names,
        "Avg latency ms",
        "Total tokens",
        "Est. cost",
    ]
    rows = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for summary in summaries:
        rows.append(
            "| "
            + " | ".join(
                [
                    summary.target_name or "",
                    summary.provider,
                    summary.model,
                    *[_fmt_float(summary.metrics_aggregate.get(metric)) for metric in metric_names],
                    _fmt_float(summary.avg_latency_ms),
                    str(summary.total_tokens or ""),
                    _fmt_cost(summary.estimated_cost, summary.currency),
                ]
            )
            + " |"
        )
    return "\n".join(rows)


def _ranking(summary: ComparisonSummary) -> str:
    metric = summary.ranking_metric
    if not metric or any(metric not in s.metrics_aggregate for s in summary.target_summaries):
        return "## Ranking\n\nNo valid comparison metric configured."
    ranked = sorted(
        summary.target_summaries,
        key=lambda target: target.metrics_aggregate[metric],
        reverse=True,
    )
    lines = [f"## Ranking by `{metric}`", ""]
    lines += [
        f"{index}. `{target.target_name or target.model}` "
        f"({target.provider}/{target.model}) - {target.metrics_aggregate[metric]:.4f}"
        for index, target in enumerate(ranked, 1)
    ]
    return "\n".join(lines)


def _target_detail(summary: EvalSummary) -> list[str]:
    lines = [
        f"### {summary.target_name or summary.model}",
        "",
        f"- Provider/model: `{summary.provider}/{summary.model}`",
        f"- Cases: `{summary.num_cases}`",
        f"- Avg latency: `{_fmt_float(summary.avg_latency_ms)}` ms",
        f"- Total tokens: `{summary.total_tokens or ''}`",
        f"- Estimated cost: `{_fmt_cost(summary.estimated_cost, summary.currency)}`",
        "",
        "| Metric | Mean |",
        "| --- | ---: |",
    ]
    lines += [
        f"| {metric} | {score:.4f} |"
        for metric, score in summary.metrics_aggregate.items()
    ]
    lines.append("")
    return lines


def _sample_cases(results: list[EvalResult], limit: int) -> list[str]:
    by_case: dict[str, list[EvalResult]] = defaultdict(list)
    for result in results:
        by_case[result.testcase_id].append(result)
    lines: list[str] = []
    for testcase_id, case_results in list(by_case.items())[:limit]:
        first = case_results[0]
        lines += [
            f"### {testcase_id}",
            "",
            f"**Input:** {first.input}",
            "",
            f"**Expected:** {first.expected_output or ''}",
            "",
        ]
        for result in case_results:
            lines += [
                f"#### {result.target_name or result.model}",
                "",
                f"**Output:** {result.model_output}",
                "",
                "**Metrics:** "
                + ", ".join(
                    f"`{metric}={score:.4f}`" for metric, score in result.metrics.items()
                ),
                "",
            ]
    return lines


def _rag_section(config: EvalConfig) -> list[str]:
    metrics = [metric for metric in config.metrics if metric.startswith("rag_")]
    return [
        "## RAG Evaluation Notes",
        "",
        "RAG test cases may include `contexts`, `expected_contexts`, and `reference_answer`.",
        "The included RAG metrics are deterministic lexical proxies, not semantic judges.",
        f"Configured RAG metrics: `{', '.join(metrics) if metrics else 'none'}`",
        "",
    ]


def _has_rag_fields(results: list[EvalResult]) -> bool:
    return any(metric.startswith("rag_") for result in results for metric in result.metrics)


def _fmt_float(value: float | None) -> str:
    return "" if value is None else f"{value:.4f}"


def _fmt_cost(value: float | None, currency: str) -> str:
    return "" if value is None else f"{value:.6f} {currency}"

from evalkit.types import EvalResult, EvalSummary


def render_markdown_report(
    results: list[EvalResult], summary: EvalSummary, description: str | None
) -> str:
    lines = [
        f"# {summary.config_name}",
        "",
        description or "No description provided.",
        "",
        f"- Provider/model: `{summary.provider}/{summary.model}`",
        f"- Cases: `{summary.num_cases}`",
        f"- Started: `{summary.started_at.isoformat()}`",
        f"- Finished: `{summary.finished_at.isoformat()}`",
        "",
        "## Aggregate Metrics",
        "",
        "| Metric | Mean |",
        "| --- | ---: |",
        *[f"| {name} | {score:.4f} |" for name, score in summary.metrics_aggregate.items()],
        "",
        "## Sample Cases",
        "",
    ]
    for result in results[:5]:
        lines += [
            f"### {result.testcase_id}",
            "",
            f"**Input:** {result.input}",
            "",
            f"**Expected:** {result.expected_output or ''}",
            "",
            f"**Model output:** {result.model_output}",
            "",
            "**Metrics:** "
            + ", ".join(f"`{name}={score:.4f}`" for name, score in result.metrics.items()),
            "",
        ]
    return "\n".join(lines)

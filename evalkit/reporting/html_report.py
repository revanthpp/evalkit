from html import escape

from evalkit.config import EvalConfig
from evalkit.reporting.markdown_report import render_markdown_report
from evalkit.types import ComparisonSummary, EvalResult


def render_html_report(
    results: list[EvalResult], summary: ComparisonSummary, config: EvalConfig
) -> str:
    markdown = escape(render_markdown_report(results, summary, config))
    return f"<!doctype html><html><body><pre>{markdown}</pre></body></html>"

from html import escape

from evalkit.reporting.markdown_report import render_markdown_report
from evalkit.types import EvalResult, EvalSummary


def render_html_report(
    results: list[EvalResult], summary: EvalSummary, description: str | None
) -> str:
    markdown = escape(render_markdown_report(results, summary, description))
    return f"<!doctype html><html><body><pre>{markdown}</pre></body></html>"

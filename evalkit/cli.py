import os
from pathlib import Path

import typer

from evalkit.config import EvalConfig, load_eval_config
from evalkit.metrics.registry import get_metric
from evalkit.models import SUPPORTED_PROVIDERS
from evalkit.runner import run_eval, save_outputs

app = typer.Typer(help="Multi-provider LLM benchmarking and evaluation.")

SECRET_ENV = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY",
}


@app.command()
def run(
    config_path: Path,
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    config = load_eval_config(config_path)
    _validate(config)
    results, summary = run_eval(config, dry_run=dry_run)
    output_dir = save_outputs(config, results, summary)
    typer.echo(f"Eval: {summary.config_name}")
    typer.echo(f"Cases: {summary.num_cases}")
    typer.echo(f"Targets: {len(summary.target_summaries)}")
    typer.echo(f"Output directory: {output_dir}")
    if len(summary.target_summaries) > 1:
        typer.echo("")
        typer.echo("Comparison:")
        typer.echo("target | provider | model | metrics")
        typer.echo("--- | --- | --- | ---")
        for target in summary.target_summaries:
            metrics = ", ".join(
                f"{name}={score:.4f}" for name, score in target.metrics_aggregate.items()
            )
            typer.echo(
                f"{target.target_name or target.model} | {target.provider} | "
                f"{target.model} | {metrics}"
            )


@app.command("validate-config")
def validate_config(
    config_path: Path,
    check_secrets: bool = typer.Option(False, "--check-secrets"),
) -> None:
    config = load_eval_config(config_path)
    _validate(config, check_secrets=check_secrets)
    typer.echo(f"Config OK: {config_path}")


def _validate(config: EvalConfig, check_secrets: bool = False) -> None:
    case_path = Path(config.testcases_path)
    if not case_path.exists():
        raise typer.BadParameter(f"testcases_path does not exist: {case_path}")
    for metric in config.metrics:
        get_metric(metric)
    for target in config.resolved_targets():
        if target.provider not in SUPPORTED_PROVIDERS:
            supported = ", ".join(SUPPORTED_PROVIDERS)
            raise typer.BadParameter(
                f"Unsupported provider '{target.provider}'. Supported providers: {supported}"
            )
        missing_secret = target.provider in SECRET_ENV and not os.getenv(
            SECRET_ENV[target.provider]
        )
        if check_secrets and missing_secret:
            typer.echo(f"Warning: {SECRET_ENV[target.provider]} is not set", err=True)
        if check_secrets and target.provider == "ollama":
            typer.echo("Warning: Ollama server availability is checked during run", err=True)


if __name__ == "__main__":
    app()

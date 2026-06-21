from pathlib import Path

import typer

from evalkit.config import load_eval_config
from evalkit.metrics.registry import get_metric
from evalkit.runner import run_eval, save_outputs

app = typer.Typer(help="Config-driven LLM evaluation harness.")


@app.command()
def run(
    config_path: Path,
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    config = load_eval_config(config_path)
    _validate(config_path)
    results, summary = run_eval(config, dry_run=dry_run)
    output_dir = save_outputs(config, results, summary)
    typer.echo(f"Eval: {summary.config_name}")
    typer.echo(f"Provider/model: {summary.provider}/{summary.model}")
    typer.echo(f"Cases: {summary.num_cases}")
    typer.echo(f"Aggregate metrics: {summary.metrics_aggregate}")
    typer.echo(f"Output directory: {output_dir}")


@app.command("validate-config")
def validate_config(config_path: Path) -> None:
    _validate(config_path)
    typer.echo(f"Config OK: {config_path}")


def _validate(config_path: Path) -> None:
    config = load_eval_config(config_path)
    case_path = Path(config.testcases_path)
    if not case_path.exists():
        raise typer.BadParameter(f"testcases_path does not exist: {case_path}")
    for metric in config.metrics:
        get_metric(metric)


if __name__ == "__main__":
    app()

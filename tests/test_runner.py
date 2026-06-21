from pathlib import Path

from evalkit.config import EvalConfig
from evalkit.models.base import BaseLLMClient
from evalkit.runner import run_eval, save_outputs


class DummyClient(BaseLLMClient):
    def generate(self, prompt: str, **kwargs: object) -> str:
        return prompt.upper()


def _config(path: Path, output_dir: Path) -> EvalConfig:
    return EvalConfig(
        name="demo",
        provider="openai",
        model="dummy",
        metrics=["exact_match", "length_deviation"],
        testcases_path=str(path),
        output_dir=str(output_dir),
    )


def test_run_eval_with_dummy_client(monkeypatch, tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    cases.write_text('{"id":"1","input":"hello","expected_output":"HELLO","metadata":{}}\n')
    monkeypatch.setattr("evalkit.runner.build_client", lambda config: DummyClient())

    results, summary = run_eval(_config(cases, tmp_path / "out"))

    assert results[0].model_output == "HELLO"
    assert summary.metrics_aggregate["exact_match"] == 1.0


def test_dry_run_skips_model_and_saves_outputs(tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    output_dir = tmp_path / "out"
    cases.write_text('{"id":"1","input":"hello","expected_output":"","metadata":{}}\n')

    results, summary = run_eval(_config(cases, output_dir), dry_run=True)
    saved_dir = save_outputs(_config(cases, output_dir), results, summary)

    assert results[0].model_output == ""
    assert (saved_dir / "results.jsonl").exists()
    assert (saved_dir / "summary.json").exists()
    assert (saved_dir / "report.md").exists()

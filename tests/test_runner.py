from pathlib import Path

from evalkit.config import EvalConfig
from evalkit.models.base import BaseLLMClient
from evalkit.reporting.markdown_report import render_markdown_report
from evalkit.runner import run_eval, save_outputs
from evalkit.types import GenerationMetadata, GenerationResponse, PricingConfig


class DummyClient(BaseLLMClient):
    def generate(self, prompt: str, **kwargs: object) -> GenerationResponse:
        text = prompt.upper()
        return GenerationResponse(
            text=text,
            metadata=GenerationMetadata(
                provider=self.provider,
                model=self.model,
                latency_ms=10.0,
                input_tokens=2,
                output_tokens=3,
                total_tokens=5,
                estimated_cost=self.estimate_cost(2, 3),
            ),
        )


def _cases(path: Path) -> None:
    path.write_text('{"id":"1","input":"hello","expected_output":"HELLO","metadata":{}}\n')


def test_cost_estimation() -> None:
    client = DummyClient(
        "openai",
        "dummy",
        pricing=PricingConfig(input_per_1m_tokens=1.0, output_per_1m_tokens=2.0),
    )
    assert client.estimate_cost(1_000_000, 500_000) == 2.0
    assert client.estimate_cost(None, 1) is None


def test_run_eval_with_dummy_multi_target_clients(monkeypatch, tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    _cases(cases)
    config = EvalConfig(
        name="demo",
        metrics=["exact_match", "length_deviation"],
        testcases_path=str(cases),
        output_dir=str(tmp_path / "out"),
        targets=[
            {"name": "a", "provider": "openai", "model": "dummy-a"},
            {"name": "b", "provider": "ollama", "model": "dummy-b"},
        ],
    )
    monkeypatch.setattr(
        "evalkit.runner.build_client",
        lambda target: DummyClient(target.provider, target.model, target.pricing),
    )

    results, summary = run_eval(config)

    assert len(results) == 2
    assert [result.target_name for result in results] == ["a", "b"]
    assert len(summary.target_summaries) == 2
    assert summary.target_summaries[0].total_tokens == 5


def test_dry_run_creates_result_per_target_case_and_saves_outputs(tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    _cases(cases)
    config = EvalConfig(
        name="demo",
        metrics=["exact_match"],
        testcases_path=str(cases),
        output_dir=str(tmp_path / "out"),
        targets=[
            {"name": "a", "provider": "openai", "model": "dummy-a"},
            {"name": "b", "provider": "gemini", "model": "dummy-b"},
        ],
    )

    results, summary = run_eval(config, dry_run=True)
    saved_dir = save_outputs(config, results, summary)

    assert len(results) == 2
    assert all(result.model_output == "" for result in results)
    assert (saved_dir / "results.jsonl").exists()
    assert (saved_dir / "summary.json").exists()
    assert (saved_dir / "comparison.csv").exists()
    assert (saved_dir / "report.md").exists()


def test_report_generation_with_comparison_summary(tmp_path: Path) -> None:
    cases = tmp_path / "cases.jsonl"
    _cases(cases)
    config = EvalConfig(
        name="demo",
        metrics=["exact_match"],
        comparison_metric="exact_match",
        testcases_path=str(cases),
        output_dir=str(tmp_path / "out"),
        provider="openai",
        model="dummy",
    )
    results, summary = run_eval(config, dry_run=True)
    report = render_markdown_report(results, summary, config)
    assert "Model Comparison" in report
    assert "Ranking by `exact_match`" in report

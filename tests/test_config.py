from pathlib import Path

import pytest

from evalkit.config import load_eval_config


def test_load_config_ignores_unknown_fields(tmp_path: Path) -> None:
    path = tmp_path / "eval.yml"
    path.write_text(
        """
name: demo
provider: openai
model: gpt-4.1-mini
metrics: [exact_match]
testcases_path: cases.jsonl
output_dir: outputs/demo
future_field: ignored
"""
    )
    config = load_eval_config(path)
    assert config.name == "demo"
    assert config.metrics == ["exact_match"]


def test_load_config_requires_metrics(tmp_path: Path) -> None:
    path = tmp_path / "eval.yml"
    path.write_text(
        """
name: demo
provider: openai
model: gpt-4.1-mini
metrics: []
testcases_path: cases.jsonl
output_dir: outputs/demo
"""
    )
    with pytest.raises(ValueError, match="metrics"):
        load_eval_config(path)

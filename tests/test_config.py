from pathlib import Path

import pytest

from evalkit.config import load_eval_config


def test_legacy_config_still_resolves_single_target(tmp_path: Path) -> None:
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
    targets = config.resolved_targets()
    assert targets[0].provider == "openai"
    assert targets[0].model == "gpt-4.1-mini"


def test_multi_target_config_parses(tmp_path: Path) -> None:
    path = tmp_path / "eval.yml"
    path.write_text(
        """
name: demo
metrics: [similarity]
testcases_path: cases.jsonl
output_dir: outputs/demo
targets:
  - name: local
    provider: ollama
    model: llama3.2
  - name: remote
    provider: gemini
    model: gemini-2.5-flash
"""
    )
    config = load_eval_config(path)
    assert [target.name for target in config.resolved_targets()] == ["local", "remote"]


def test_load_config_requires_targets_or_legacy_model(tmp_path: Path) -> None:
    path = tmp_path / "eval.yml"
    path.write_text(
        """
name: demo
metrics: [exact_match]
testcases_path: cases.jsonl
output_dir: outputs/demo
"""
    )
    with pytest.raises(ValueError, match="targets"):
        load_eval_config(path)

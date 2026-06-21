from pathlib import Path

import pytest

from evalkit.data.loader import load_testcases


def test_load_jsonl(tmp_path: Path) -> None:
    path = tmp_path / "cases.jsonl"
    path.write_text(
        '{"id":"1","input":"Hi","expected_output":"Hello","metadata":{"slice":"greeting"}}\n'
    )
    cases = load_testcases(path)
    assert cases[0].id == "1"
    assert cases[0].metadata == {"slice": "greeting"}


def test_load_csv_captures_extra_columns(tmp_path: Path) -> None:
    path = tmp_path / "cases.csv"
    path.write_text("id,input,expected_output,slice\n1,Hi,Hello,greeting\n")
    cases = load_testcases(path)
    assert cases[0].expected_output == "Hello"
    assert cases[0].metadata == {"slice": "greeting"}


def test_load_csv_requires_id_and_input(tmp_path: Path) -> None:
    path = tmp_path / "cases.csv"
    path.write_text("id,expected_output\n1,Hello\n")
    with pytest.raises(ValueError, match="input"):
        load_testcases(path)

import csv
import json
from pathlib import Path
from typing import Any

from evalkit.types import TestCase


def load_testcases(path: str | Path) -> list[TestCase]:
    path = Path(path)
    if path.suffix.lower() == ".jsonl":
        return _load_jsonl(path)
    if path.suffix.lower() == ".csv":
        return _load_csv(path)
    raise ValueError(f"Unsupported testcase format: {path.suffix}. Use .jsonl or .csv.")


def _load_jsonl(path: Path) -> list[TestCase]:
    cases: list[TestCase] = []
    with path.open() as f:
        for line_no, line in enumerate(f, 1):
            if line.strip():
                try:
                    cases.append(TestCase.model_validate(json.loads(line)))
                except Exception as exc:
                    raise ValueError(f"Invalid JSONL testcase at {path}:{line_no}: {exc}") from exc
    return cases


def _load_csv(path: Path) -> list[TestCase]:
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        missing = {"id", "input"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(sorted(missing))}")
        return [_csv_row_to_case(row) for row in reader]


def _csv_row_to_case(row: dict[str, Any]) -> TestCase:
    core = {"id", "input", "expected_output"}
    return TestCase(
        id=row["id"],
        input=row["input"],
        expected_output=row.get("expected_output") or None,
        metadata={k: v for k, v in row.items() if k not in core},
    )

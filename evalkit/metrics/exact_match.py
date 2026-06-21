import re

from evalkit.types import TestCase


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def exact_match(testcase: TestCase, model_output: str) -> float:
    if testcase.expected_output is None:
        return 0.0
    return float(normalize(testcase.expected_output) == normalize(model_output))

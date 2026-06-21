from evalkit.metrics.exact_match import exact_match
from evalkit.metrics.length_deviation import length_deviation
from evalkit.metrics.similarity import similarity
from evalkit.types import TestCase


def test_exact_match_normalizes_text() -> None:
    case = TestCase(id="1", input="x", expected_output=" Hello   WORLD ")
    assert exact_match(case, "hello world") == 1.0


def test_similarity_returns_ratio() -> None:
    case = TestCase(id="1", input="x", expected_output="hello")
    assert 0.7 < similarity(case, "hallo") < 1.0


def test_length_deviation_scores_relative_length() -> None:
    case = TestCase(id="1", input="x", expected_output="abcd")
    assert length_deviation(case, "ab") == 0.5


def test_length_deviation_handles_empty_expected() -> None:
    case = TestCase(id="1", input="x", expected_output="")
    assert length_deviation(case, "") == 1.0
    assert length_deviation(case, "x") == 0.0

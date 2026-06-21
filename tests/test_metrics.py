from evalkit.metrics.exact_match import exact_match
from evalkit.metrics.length_deviation import length_deviation
from evalkit.metrics.rag_answer_context_overlap import rag_answer_context_overlap
from evalkit.metrics.rag_context_contains_answer import rag_context_contains_answer
from evalkit.metrics.registry import METRIC_REGISTRY
from evalkit.metrics.similarity import similarity
from evalkit.types import TestCase


def test_metric_registry_includes_classic_and_rag_metrics() -> None:
    assert {
        "exact_match",
        "similarity",
        "length_deviation",
        "rag_context_contains_answer",
        "rag_answer_context_overlap",
    } <= set(METRIC_REGISTRY)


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


def test_rag_context_contains_answer() -> None:
    case = TestCase(id="1", input="x", reference_answer="blue sky", contexts=["The blue sky."])
    assert rag_context_contains_answer(case, "") == 1.0


def test_rag_answer_context_overlap() -> None:
    case = TestCase(id="1", input="x", contexts=["Evalkit writes useful reports."])
    assert rag_answer_context_overlap(case, "Evalkit writes reports quickly") == 0.75

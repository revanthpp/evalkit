from rapidfuzz.distance import Levenshtein

from evalkit.types import TestCase


def similarity(testcase: TestCase, model_output: str) -> float:
    return (
        Levenshtein.normalized_similarity(testcase.expected_output, model_output)
        if testcase.expected_output is not None
        else 0.0
    )

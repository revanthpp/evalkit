import re

from evalkit.types import TestCase


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def rag_context_contains_answer(testcase: TestCase, model_output: str) -> float:
    """Crude deterministic proxy: checks if the gold answer appears in retrieved context."""
    del model_output
    answer = testcase.reference_answer or testcase.expected_output
    if not answer or not testcase.contexts:
        return 0.0
    return float(_normalize(answer) in _normalize(" ".join(testcase.contexts)))

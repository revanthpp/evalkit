import re

from evalkit.types import TestCase

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "for",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "with",
}


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOPWORDS}


def rag_answer_context_overlap(testcase: TestCase, model_output: str) -> float:
    """Lexical grounding proxy, not proof of RAG faithfulness or answer correctness."""
    output_tokens = _tokens(model_output)
    if not output_tokens or not testcase.contexts:
        return 0.0
    context_tokens = _tokens(" ".join(testcase.contexts))
    return len(output_tokens & context_tokens) / len(output_tokens)

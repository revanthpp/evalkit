from collections.abc import Callable

from evalkit.metrics.exact_match import exact_match
from evalkit.metrics.length_deviation import length_deviation
from evalkit.metrics.similarity import similarity
from evalkit.types import TestCase

Metric = Callable[[TestCase, str], float]

METRIC_REGISTRY: dict[str, Metric] = {
    "exact_match": exact_match,
    "length_deviation": length_deviation,
    "similarity": similarity,
}


def get_metric(name: str) -> Metric:
    try:
        return METRIC_REGISTRY[name]
    except KeyError as exc:
        known = ", ".join(sorted(METRIC_REGISTRY))
        raise ValueError(f"Unknown metric '{name}'. Available metrics: {known}") from exc

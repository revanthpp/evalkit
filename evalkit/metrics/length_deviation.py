from evalkit.types import TestCase


def length_deviation(testcase: TestCase, model_output: str) -> float:
    """Simple format/verbosity proxy based only on expected vs. actual character length."""
    if testcase.expected_output is None:
        return 0.0
    expected_len, actual_len = len(testcase.expected_output), len(model_output)
    if expected_len == 0:
        return float(actual_len == 0)
    return max(0.0, 1.0 - abs(actual_len - expected_len) / expected_len)

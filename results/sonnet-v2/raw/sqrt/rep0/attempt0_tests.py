import math

import pytest

from sqrt import sqrt


def test_docstring_example():
    assert sqrt(2, 0.01) == pytest.approx(1.4166666666666665, rel=1e-15)


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        (1, 0.1, 1.025),
        (2, 0.5, 1.5),
        (2, 0.1, 1.4166666666666665),
        (2, 0.001, 1.4142156862745097),
        (3, 0.1, 1.75),
        (3, 0.01, 1.7321428571428572),
        (9, 2.0, 3.25),
        (9, 0.1, 3.0096153846153846),
        (16, 10.0, 5.0),
        (16, 1.0, 4.1),
    ],
)
def test_exact_newton_iterates(x, epsilon, expected):
    assert sqrt(x, epsilon) == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        (2, 10.0, 1.0),
        (10, 100.0, 5.0),
        (1, 1.0, 0.5),
        (16, 50.0, 8.0),
    ],
)
def test_initial_guess_returned_when_already_within_tolerance(
    x, epsilon, expected
):
    assert sqrt(x, epsilon) == expected


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        # |x - approx**2| equals epsilon exactly, so iteration must stop
        (1, 0.75, 0.5),
        (2, 1.0, 1.0),
        (2, 0.25, 1.5),
        (16, 48.0, 8.0),
        (16, 9.0, 5.0),
    ],
)
def test_stops_when_residual_equals_epsilon(x, epsilon, expected):
    assert sqrt(x, epsilon) == expected


def test_continues_when_residual_slightly_exceeds_epsilon():
    assert sqrt(2, 0.999) == 1.5


@pytest.mark.parametrize("epsilon", [10.0, 0.1, 1e-12])
def test_four_is_exact_from_initial_guess(epsilon):
    assert sqrt(4, epsilon) == 2.0


@pytest.mark.parametrize(
    "x",
    [1, 1.0, 1.0000001, 1.5, 2, 3, 3.999, 4.001, 5, 10, 99.5, 12345.678, 1e6],
)
@pytest.mark.parametrize("epsilon", [1.0, 0.1, 1e-3, 1e-6, 1e-9])
def test_result_within_epsilon_of_true_root(x, epsilon):
    result = sqrt(x, epsilon)
    assert math.sqrt(x) - epsilon <= result <= math.sqrt(x) + epsilon


@pytest.mark.parametrize("x", [1, 2, 3, 7, 50])
def test_tight_tolerance_gives_high_precision(x):
    assert sqrt(x, 1e-12) == pytest.approx(math.sqrt(x), abs=1e-12)


@pytest.mark.parametrize("root", [1, 3, 5, 12, 100, 1000])
def test_perfect_squares(root):
    assert sqrt(root * root, 1e-8) == pytest.approx(root, abs=1e-8)


@pytest.mark.parametrize(
    "x, epsilon",
    [
        (1e10, 1e-3),
        (1e20, 1e6),
        (1e100, 1e88),
    ],
)
def test_large_inputs(x, epsilon):
    result = sqrt(x, epsilon)
    assert abs(result - math.sqrt(x)) <= epsilon
    assert abs(x - result ** 2) <= epsilon


def test_returns_float_for_integer_input():
    result = sqrt(9, 0.01)
    assert isinstance(result, float)

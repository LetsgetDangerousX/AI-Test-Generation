import math

import pytest

from sqrt import sqrt


def test_docstring_example():
    assert sqrt(2, 0.01) == pytest.approx(1.4166666666666665, rel=1e-15)


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        (2, 0.5, 1.5),
        (2, 0.001, 1.4142156862745097),
        (9, 2.0, 3.25),
        (9, 0.1, 3.0096153846153846),
        (9, 0.01, 3.000015360039322),
        (1, 0.5, 1.025),
        (16, 20.0, 5.0),
        (16, 2.0, 4.1),
    ],
)
def test_exact_iterates(x, epsilon, expected):
    assert sqrt(x, epsilon) == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        # residual of the initial guess equals epsilon exactly
        (2, 1.0, 1.0),
        (1, 0.75, 0.5),
        (16, 48.0, 8.0),
        # residual after one step equals epsilon exactly
        (2, 0.25, 1.5),
        (16, 9.0, 5.0),
    ],
)
def test_stops_when_residual_equals_epsilon(x, epsilon, expected):
    assert sqrt(x, epsilon) == expected


def test_iterates_when_residual_just_above_epsilon():
    assert sqrt(2, 0.999) == 1.5


@pytest.mark.parametrize("epsilon", [10.0, 0.1, 1e-10])
def test_initial_guess_exact_for_four(epsilon):
    assert sqrt(4, epsilon) == 2.0


def test_large_epsilon_returns_initial_guess():
    assert sqrt(16, 100.0) == 8.0


@pytest.mark.parametrize(
    "x", [1, 1.0, 1.0001, 1.5, 2, 3, 4, 5, 10, 100, 12345.678, 1e6]
)
@pytest.mark.parametrize("epsilon", [1.0, 0.1, 1e-3, 1e-6, 1e-9])
def test_result_within_epsilon_of_true_root(x, epsilon):
    result = sqrt(x, epsilon)
    assert math.sqrt(x) - epsilon <= result <= math.sqrt(x) + epsilon


@pytest.mark.parametrize("x", [1, 2, 3, 7, 50, 1000])
@pytest.mark.parametrize("epsilon", [0.5, 0.01, 1e-8])
def test_residual_within_epsilon(x, epsilon):
    result = sqrt(x, epsilon)
    assert abs(x - result ** 2) <= epsilon


@pytest.mark.parametrize(
    "x, root",
    [(1, 1.0), (25, 5.0), (144, 12.0), (1e10, 1e5)],
)
def test_perfect_squares_with_tight_epsilon(x, root):
    assert sqrt(x, 1e-5) == pytest.approx(root, abs=1e-5)


def test_very_large_input():
    assert sqrt(1e20, 1e6) == pytest.approx(1e10, rel=1e-12)


def test_high_precision():
    assert sqrt(2, 1e-12) == pytest.approx(math.sqrt(2), abs=1e-12)


def test_returns_float_for_int_input():
    result = sqrt(4, 1)
    assert isinstance(result, float)
    assert result == 2.0

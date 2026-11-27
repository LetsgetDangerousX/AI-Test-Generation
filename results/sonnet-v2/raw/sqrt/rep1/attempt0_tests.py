import math

import pytest

from sqrt import sqrt


def test_docstring_example():
    assert sqrt(2, 0.01) == 1.4166666666666665


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        # Initial guess x / 2 is already good enough
        (1, 1, 0.5),
        (2, 1.5, 1.0),
        (9, 12, 4.5),
        (16, 100, 8.0),
        # One Newton step
        (1, 0.7, 1.25),
        (2, 0.5, 1.5),
        (9, 2, 3.25),
        (16, 10, 5.0),
        # Two Newton steps
        (2, 0.01, 1.4166666666666665),
    ],
)
def test_exact_result_for_given_tolerance(x, epsilon, expected):
    assert sqrt(x, epsilon) == expected


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        # The residual |x - approx ** 2| equals epsilon exactly
        (1, 0.75, 0.5),
        (1, 0.5625, 1.25),
        (2, 1, 1.0),
        (2, 0.25, 1.5),
        (9, 11.25, 4.5),
        (9, 1.5625, 3.25),
        (16, 48, 8.0),
        (16, 9, 5.0),
    ],
)
def test_stops_when_residual_equals_epsilon(x, epsilon, expected):
    assert sqrt(x, epsilon) == expected


@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        (1, 0.74, 1.25),
        (2, 0.99, 1.5),
        (2, 0.24, 1.4166666666666665),
        (9, 11.24, 3.25),
        (16, 47.9, 5.0),
    ],
)
def test_iterates_when_residual_slightly_above_epsilon(x, epsilon, expected):
    assert sqrt(x, epsilon) == expected


def test_several_iterations_value():
    assert sqrt(9, 0.01) == pytest.approx(3.000015360039322, rel=0, abs=1e-14)


@pytest.mark.parametrize("epsilon", [10.0, 0.1, 1e-6, 1e-12])
def test_four_has_exact_initial_guess(epsilon):
    result = sqrt(4, epsilon)
    if epsilon >= 3:
        assert result == 2.0
    else:
        assert result == 2.0


@pytest.mark.parametrize(
    "x, epsilon",
    [
        (1, 1e-12),
        (1.0000001, 1e-10),
        (1.5, 1e-8),
        (2, 1e-12),
        (3, 1e-10),
        (3.999, 1e-9),
        (4.001, 1e-9),
        (10, 1e-9),
        (25, 1e-9),
        (123.456, 1e-8),
        (10000, 1e-6),
        (1e10, 1e-3),
        (1e20, 1e6),
        (1e100, 1e88),
    ],
)
def test_result_within_epsilon_of_true_root(x, epsilon):
    result = sqrt(x, epsilon)
    assert abs(result - math.sqrt(x)) <= epsilon
    assert abs(x - result ** 2) <= epsilon


@pytest.mark.parametrize("x", [1, 1.25, 2, 5, 50, 1000])
@pytest.mark.parametrize("epsilon", [5.0, 1.0, 0.1, 0.001, 1e-7])
def test_specification_interval_over_grid(x, epsilon):
    result = sqrt(x, epsilon)
    root = math.sqrt(x)
    assert root - epsilon <= result <= root + epsilon


def test_returns_float_for_integer_input():
    result = sqrt(16, 100)
    assert isinstance(result, float)


def test_missing_epsilon_raises_type_error():
    with pytest.raises(TypeError):
        sqrt(2)


def test_non_numeric_input_raises_type_error():
    with pytest.raises(TypeError):
        sqrt("2", 0.01)

import math

import pytest

from sqrt import sqrt


def test_spec_example_exact():
    assert sqrt(2, 0.01) == 1.4166666666666665


def test_perfect_square_returns_immediately():
    # x/2 == 2 and x - 4 == 0, so loop never runs
    assert sqrt(4, 1e-12) == 2.0


def test_initial_guess_returned_when_within_epsilon_large():
    # approx = 0.5, |1 - 0.25| = 0.75 <= 1
    assert sqrt(1, 1) == 0.5


def test_boundary_equal_to_epsilon_does_not_iterate():
    # approx = 1.5, |3 - 2.25| = 0.75 == epsilon -> loop condition is strict
    assert sqrt(3, 0.75) == 1.5


def test_boundary_equal_to_epsilon_x2():
    # approx = 1.0, |2 - 1| = 1 == epsilon -> returns 1.0
    assert sqrt(2, 1) == 1.0


def test_just_below_boundary_iterates_once():
    # eps slightly smaller than 0.75 forces one Newton step from 1.5
    expected = 0.5 * (1.5 + 3 / 1.5)
    assert sqrt(3, 0.74) == expected


def test_one_iteration_then_stop_x2():
    # 1 -> 1.5 ; |2-2.25|=0.25 <= 0.25 stops
    assert sqrt(2, 0.25) == 1.5


@pytest.mark.parametrize(
    "x",
    [1, 1.0, 1.5, 2, 3, 5, 10, 16, 25, 50, 99.9, 100, 1000, 12345.678, 1e6, 1e10],
)
@pytest.mark.parametrize("eps", [1.0, 0.1, 0.01, 1e-6, 1e-10])
def test_result_within_epsilon_of_true_sqrt(x, eps):
    r = sqrt(x, eps)
    assert abs(r - math.sqrt(x)) <= eps + 1e-9


@pytest.mark.parametrize("x", [1, 2, 3, 7, 10, 100, 12345.0, 1e8])
def test_tight_epsilon_close_to_math_sqrt(x):
    assert sqrt(x, 1e-10) == pytest.approx(math.sqrt(x), abs=1e-9, rel=1e-12)


@pytest.mark.parametrize("x", [1, 2, 9, 50, 400, 1e6])
def test_result_is_positive(x):
    assert sqrt(x, 0.001) > 0


@pytest.mark.parametrize("x", [4, 9, 16, 25, 100, 144, 10000])
def test_perfect_squares_accurate(x):
    assert sqrt(x, 1e-9) == pytest.approx(math.isqrt(x), abs=1e-8)


def test_smaller_epsilon_not_less_accurate():
    x = 7
    coarse = abs(sqrt(x, 0.5) - math.sqrt(x))
    fine = abs(sqrt(x, 1e-9) - math.sqrt(x))
    assert fine <= coarse


def test_returns_float():
    assert isinstance(sqrt(2, 0.01), float)
    assert isinstance(sqrt(10, 1e-6), float)


def test_float_inputs_example():
    assert sqrt(2.0, 0.01) == 1.4166666666666665


def test_squared_result_close_to_x():
    r = sqrt(30, 1e-8)
    assert abs(r * r - 30) <= 1e-8

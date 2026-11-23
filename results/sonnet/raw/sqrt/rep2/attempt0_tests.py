import math

import pytest

from sqrt import sqrt


def test_spec_example():
    assert sqrt(2, 0.01) == pytest.approx(1.4166666666666665, rel=1e-12)


def test_perfect_square_four_exact():
    # initial guess x/2 == 2.0 is already exact, so it returns immediately
    assert sqrt(4, 1e-9) == 2.0


def test_large_epsilon_returns_initial_guess():
    # |2 - 1^2| = 1 <= 100, so the initial guess x/2 is returned
    assert sqrt(2, 100) == 1.0


def test_x_one_epsilon_one_returns_initial_guess():
    # approx 0.5, |1 - 0.25| = 0.75 <= 1
    assert sqrt(1, 1) == 0.5


def test_x_one_one_iteration():
    # 0.75 > 0.6 so one step: 1.25; |1 - 1.5625| = 0.5625 <= 0.6
    assert sqrt(1, 0.6) == pytest.approx(1.25, rel=1e-12)


def test_boundary_residual_equal_epsilon_stops():
    # residual 0.75 == epsilon: loop condition is strict '>' so no iteration
    assert sqrt(1, 0.75) == 0.5


def test_just_below_boundary_iterates():
    assert sqrt(1, 0.7499) == pytest.approx(1.25, rel=1e-12)


@pytest.mark.parametrize(
    "x",
    [1, 1.5, 2, 3, 4, 9, 10, 16, 25, 100, 12345.678, 1e6],
)
@pytest.mark.parametrize("eps", [1.0, 0.1, 0.01, 1e-4, 1e-6])
def test_within_epsilon_of_true_sqrt(x, eps):
    r = sqrt(x, eps)
    assert abs(r - math.sqrt(x)) <= eps


@pytest.mark.parametrize("x", [1, 2, 7, 50, 1000, 99999.5])
@pytest.mark.parametrize("eps", [0.5, 0.01, 1e-5])
def test_residual_within_epsilon(x, eps):
    r = sqrt(x, eps)
    assert abs(x - r * r) <= eps


@pytest.mark.parametrize("x", [1, 2, 10, 144, 1e5])
def test_tight_epsilon_close_to_math_sqrt(x):
    assert sqrt(x, 1e-9) == pytest.approx(math.sqrt(x), abs=1e-9)


@pytest.mark.parametrize("x", [1, 2, 10, 144, 1e5])
def test_result_positive(x):
    assert sqrt(x, 0.01) > 0


def test_returns_float():
    assert isinstance(sqrt(2, 0.01), float)


def test_tighter_epsilon_not_less_accurate():
    x = 7
    loose = abs(sqrt(x, 0.5) - math.sqrt(x))
    tight = abs(sqrt(x, 1e-8) - math.sqrt(x))
    assert tight <= loose
    assert tight <= 1e-8


def test_large_x():
    r = sqrt(1e6, 1e-4)
    assert r == pytest.approx(1000.0, abs=1e-4)


def test_integer_and_float_inputs_agree():
    assert sqrt(9, 0.001) == sqrt(9.0, 0.001)

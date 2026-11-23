import math
import pytest

from sqrt import sqrt


def test_spec_example():
    assert sqrt(2, 0.01) == pytest.approx(1.4166666666666665, rel=1e-12)


def test_perfect_square_returns_initial_guess_exactly():
    # x/2 == 2 and 2**2 == 4, so the loop never runs
    assert sqrt(4, 1e-9) == 2.0


def test_large_epsilon_returns_initial_guess_x2():
    # |2 - 1| = 1 is not > 1, so no iteration happens
    assert sqrt(2, 1) == 1.0


def test_large_epsilon_x1_returns_half():
    assert sqrt(1, 1) == 0.5


def test_single_iteration_x3():
    # 1.5 -> 1.75, then |3 - 3.0625| = 0.0625 <= 0.5
    assert sqrt(3, 0.5) == pytest.approx(1.75, rel=1e-12)


def test_boundary_epsilon_equal_to_residual_stops():
    # residual at 1.5 for x=3 is exactly 0.75; not > 0.75, so returns 1.5
    assert sqrt(3, 0.75) == 1.5


def test_just_below_boundary_iterates():
    assert sqrt(3, 0.74) == pytest.approx(1.75, rel=1e-12)


@pytest.mark.parametrize("x", [1, 1.0, 1.5, 2, 3, 4, 5, 9, 10, 16, 25, 100, 12345.678, 1e6, 1e10])
@pytest.mark.parametrize("eps", [1.0, 0.1, 0.01, 1e-6])
def test_result_within_epsilon(x, eps):
    r = sqrt(x, eps)
    assert abs(r - math.sqrt(x)) <= eps


@pytest.mark.parametrize("x", [1, 2, 7, 50, 1000, 1e6])
def test_tight_epsilon_close_to_math_sqrt(x):
    assert sqrt(x, 1e-9) == pytest.approx(math.sqrt(x), abs=1e-9)


def test_x_equal_one_tight():
    assert sqrt(1, 1e-9) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("x", [4, 9, 16, 49, 144, 10000])
def test_perfect_squares(x):
    assert sqrt(x, 1e-9) == pytest.approx(math.isqrt(x), abs=1e-9)


def test_returns_float():
    assert isinstance(sqrt(2, 0.01), float)


def test_int_inputs_work():
    assert sqrt(25, 1e-6) == pytest.approx(5.0, abs=1e-6)


def test_smaller_epsilon_not_less_accurate():
    x = 7
    e_loose = abs(sqrt(x, 0.5) - math.sqrt(x))
    e_tight = abs(sqrt(x, 1e-10) - math.sqrt(x))
    assert e_tight <= e_loose
    assert e_tight <= 1e-10


def test_result_positive():
    for x in [1, 2, 10, 1000]:
        assert sqrt(x, 1e-6) > 0

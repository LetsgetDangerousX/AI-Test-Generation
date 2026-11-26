import math

import pytest

from sqrt import sqrt


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_exact_value():
    assert sqrt(2, 0.01) == 1.4166666666666665


# ---------------------------------------------------------------------------
# Exact results where the initial guess x/2 is already accepted or the
# iteration lands on an exactly representable value
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "x, eps, expected",
    [
        (1, 10, 0.5),       # initial guess x/2 accepted immediately
        (1, 0.75, 0.5),     # boundary: |1 - 0.25| == 0.75 stops the loop
        (2, 1.0, 1.0),      # boundary: |2 - 1| == 1.0 stops at initial guess
        (2, 0.99, 1.5),     # first Newton step gives exactly 1.5
        (2, 0.25, 1.5),     # boundary: |2 - 2.25| == 0.25 stops at 1.5
        (4, 0.01, 2.0),     # perfect square, initial guess 2.0 is exact
        (4, 1e-9, 2.0),     # perfect square stays exact at tight epsilon
    ],
)
def test_exact_values(x, eps, expected):
    assert sqrt(x, eps) == expected


def test_boundary_just_below_stop_iterates():
    # With epsilon just under 0.25, the 1.5 guess is rejected and the
    # iteration continues to the same value as the spec example.
    assert sqrt(2, 0.2499) == 1.4166666666666665


def test_large_epsilon_returns_initial_guess_without_iterating():
    # |1 - 0.25| = 0.75 <= 10, so the loop never runs and x/2 is returned.
    assert sqrt(1, 10) == 0.5


def test_integer_epsilon_is_accepted():
    assert sqrt(2, 1) == 1.0


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x, eps", [(2, 0.01), (4, 0.01), (1, 10), (1e6, 1e-6)])
def test_returns_float(x, eps):
    assert isinstance(sqrt(x, eps), float)


# ---------------------------------------------------------------------------
# Specification: result lies in [sqrt(x) - eps, sqrt(x) + eps]
# ---------------------------------------------------------------------------

XS = [1, 1.5, 2, 2.5, 3, 4, 5, 7.75, 9, 10, 16, 25, 100, 123.456, 1e4, 1e6]
EPS = [1, 0.5, 0.1, 1e-2, 1e-3, 1e-6, 1e-9]


@pytest.mark.parametrize("eps", EPS)
@pytest.mark.parametrize("x", XS)
def test_result_within_spec_interval(x, eps):
    r = sqrt(x, eps)
    expected = math.sqrt(x)
    assert expected - eps <= r <= expected + eps


@pytest.mark.parametrize("eps", EPS)
@pytest.mark.parametrize("x", XS)
def test_result_satisfies_stopping_condition(x, eps):
    r = sqrt(x, eps)
    assert abs(x - r ** 2) <= eps


@pytest.mark.parametrize(
    "x, eps",
    [(1, 1e-9), (2, 1e-9), (16, 1e-9), (1e6, 1e-9), (2.5, 1e-6)],
)
def test_tight_epsilon_close_to_math_sqrt(x, eps):
    assert abs(sqrt(x, eps) - math.sqrt(x)) <= eps


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x, eps", [(2, 0.01), (10, 1e-6), (1e4, 1e-3)])
def test_repeated_calls_are_identical(x, eps):
    assert sqrt(x, eps) == sqrt(x, eps)


# ---------------------------------------------------------------------------
# Error conditions: non-numeric inputs
# ---------------------------------------------------------------------------

def test_string_x_raises_type_error():
    with pytest.raises(TypeError):
        sqrt("4", 0.1)


def test_none_x_raises_type_error():
    with pytest.raises(TypeError):
        sqrt(None, 0.1)


def test_string_epsilon_raises_type_error():
    with pytest.raises(TypeError):
        sqrt(4, "0.1")

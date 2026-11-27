import math

import pytest

from sqrt import sqrt

# Floating-point slack for comparisons against math.sqrt and residuals.
SLACK = 1e-12


def in_interval(result, x, eps):
    """Return True if result lies in [sqrt(x) - eps, sqrt(x) + eps]."""
    root = math.sqrt(x)
    return root - eps - SLACK <= result <= root + eps + SLACK


# ---------------------------------------------------------------------------
# Specification example
# ---------------------------------------------------------------------------

def test_spec_example_exact_value():
    assert sqrt(2, 0.01) == 1.4166666666666665


def test_spec_example_within_interval():
    result = sqrt(2, 0.01)
    assert in_interval(result, 2, 0.01)


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 4, 10, 2.0, 2.25, 100.5])
def test_returns_float(x):
    assert isinstance(sqrt(x, 0.001), float)


# ---------------------------------------------------------------------------
# Interval property over a sweep of inputs and tolerances
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 1.5, 2, 3, 5, 10, 100, 12345.678])
@pytest.mark.parametrize("eps", [1, 0.1, 0.01, 1e-3, 1e-6, 1e-9])
def test_result_lies_in_interval(x, eps):
    assert in_interval(sqrt(x, eps), x, eps)


@pytest.mark.parametrize("x", [1, 2, 7, 50, 1000])
@pytest.mark.parametrize("eps", [0.5, 1e-2, 1e-5, 1e-8])
def test_absolute_error_within_epsilon(x, eps):
    error = abs(sqrt(x, eps) - math.sqrt(x))
    assert error <= eps + SLACK


# ---------------------------------------------------------------------------
# Loop termination residual: |x - approx**2| <= eps
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 3, 10, 99, 1e6])
@pytest.mark.parametrize("eps", [1e-1, 1e-3, 1e-6])
def test_residual_within_epsilon(x, eps):
    result = sqrt(x, eps)
    assert abs(x - result * result) <= eps + SLACK


# ---------------------------------------------------------------------------
# Perfect squares
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "x, expected",
    [(1, 1.0), (4, 2.0), (9, 3.0), (16, 4.0), (25, 5.0), (100, 10.0), (10000, 100.0)],
)
def test_perfect_squares_close_to_exact_root(x, expected):
    result = sqrt(x, 1e-9)
    assert abs(result - expected) <= 1e-9 + SLACK


def test_perfect_square_with_loose_epsilon_stays_in_interval():
    # Initial guess x/2 is already within tolerance here.
    assert in_interval(sqrt(9, 100), 9, 100)


# ---------------------------------------------------------------------------
# Boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("eps", [0.75, 0.5, 0.1, 1e-6, 1e-9])
def test_boundary_x_equals_one(eps):
    result = sqrt(1, eps)
    assert in_interval(result, 1, eps)


def test_boundary_x_equals_one_result_positive():
    assert sqrt(1, 1e-6) > 0


def test_epsilon_just_above_initial_residual_returns_initial_guess_region():
    # x=2: initial guess 1.0 has residual 1.0; eps=1.5 accepts it immediately.
    result = sqrt(2, 1.5)
    assert result == 1.0
    assert in_interval(result, 2, 1.5)


def test_zero_input_returns_zero_within_interval():
    # Degenerate input: loop condition is immediately false, result is 0.0.
    result = sqrt(0, 0.1)
    assert result == 0.0
    assert in_interval(result, 0, 0.1)


def test_zero_epsilon_on_exact_square_terminates():
    # For x=4 the iteration hits 2.0 exactly, so residual 0 is not > 0.
    assert sqrt(4, 0) == 2.0


# ---------------------------------------------------------------------------
# Tolerance tightening
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("eps", [1e-2, 1e-4, 1e-6, 1e-8, 1e-10])
def test_tighter_epsilon_gives_tighter_error_bound(eps):
    x = 2
    error = abs(sqrt(x, eps) - math.sqrt(x))
    assert error <= eps + SLACK


def test_smaller_epsilon_is_more_accurate_than_loose_one():
    loose_error = abs(sqrt(2, 0.1) - math.sqrt(2))
    tight_error = abs(sqrt(2, 1e-10) - math.sqrt(2))
    assert tight_error <= loose_error


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x, eps", [(2, 0.01), (50, 1e-6), (1, 0.5)])
def test_repeated_calls_are_identical(x, eps):
    assert sqrt(x, eps) == sqrt(x, eps)


# ---------------------------------------------------------------------------
# Positivity
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 10, 1000])
def test_result_is_positive_for_valid_inputs(x):
    assert sqrt(x, 1e-6) > 0

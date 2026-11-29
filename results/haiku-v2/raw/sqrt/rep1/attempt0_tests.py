import math

import pytest

from sqrt import sqrt


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_exact_value():
    assert sqrt(2, 0.01) == 1.4166666666666665


# ---------------------------------------------------------------------------
# Output lies in [sqrt(x) - eps, sqrt(x) + eps]
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 3, 4, 5, 9, 10, 16, 25, 50, 100, 1000, 10000])
@pytest.mark.parametrize("epsilon", [1.0, 0.1, 0.01, 1e-4])
def test_result_within_epsilon_of_true_sqrt(x, epsilon):
    result = sqrt(x, epsilon)
    expected = math.sqrt(x)
    assert expected - epsilon <= result <= expected + epsilon


@pytest.mark.parametrize("x", range(1, 60))
def test_integer_range_within_bounds(x):
    epsilon = 0.01
    result = sqrt(x, epsilon)
    assert abs(result - math.sqrt(x)) <= epsilon


# ---------------------------------------------------------------------------
# Stopping invariant: |x - approx**2| <= epsilon on return
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 3, 7, 10, 50, 100, 12345])
@pytest.mark.parametrize("epsilon", [0.5, 0.01, 1e-6])
def test_residual_within_epsilon_on_return(x, epsilon):
    result = sqrt(x, epsilon)
    assert abs(x - result ** 2) <= epsilon


# ---------------------------------------------------------------------------
# Perfect squares and boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "x, expected",
    [
        (1, 1.0),
        (4, 2.0),
        (9, 3.0),
        (16, 4.0),
        (100, 10.0),
    ],
)
def test_perfect_squares_close_to_exact(x, expected):
    result = sqrt(x, 1e-9)
    assert abs(result - expected) <= 1e-9


def test_x_equals_one_boundary():
    result = sqrt(1, 0.01)
    assert abs(result - 1.0) <= 0.01


def test_x_equals_one_tight_epsilon():
    result = sqrt(1, 1e-9)
    assert abs(result - 1.0) <= 1e-9


def test_large_x_moderate_epsilon():
    result = sqrt(1e6, 1e-3)
    assert abs(result - 1000.0) <= 1e-3


# ---------------------------------------------------------------------------
# Early termination: a loose epsilon returns the first approximation x/2
# ---------------------------------------------------------------------------

def test_loose_epsilon_returns_initial_guess_exactly():
    # approx0 = 1.0, residual = |2 - 1| = 1 <= 10, so loop never runs
    assert sqrt(2, 10) == 1.0


def test_perfect_initial_guess_returned_exactly():
    # approx0 = 2.0, residual = 0 <= 0.5
    assert sqrt(4, 0.5) == 2.0


def test_loose_epsilon_large_x_returns_half_x():
    # approx0 = 50.0, residual = |100 - 2500| = 2400 <= 5000
    assert sqrt(100, 5000) == 50.0


# ---------------------------------------------------------------------------
# Epsilon monotonicity: smaller epsilon never gives a worse residual
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [2, 10, 99])
def test_smaller_epsilon_gives_more_accurate_result(x):
    coarse = sqrt(x, 0.1)
    fine = sqrt(x, 1e-6)
    true_value = math.sqrt(x)
    assert abs(fine - true_value) <= abs(coarse - true_value) + 1e-12
    assert abs(fine - true_value) <= 1e-6


# ---------------------------------------------------------------------------
# Monotonicity in x
# ---------------------------------------------------------------------------

def test_result_is_nondecreasing_in_x():
    epsilon = 1e-6
    values = [sqrt(x, epsilon) for x in range(1, 30)]
    assert all(a <= b for a, b in zip(values, values[1:]))


# ---------------------------------------------------------------------------
# Types and input forms
# ---------------------------------------------------------------------------

def test_returns_float_for_int_input():
    result = sqrt(4, 0.1)
    assert isinstance(result, float)


def test_returns_float_for_float_input():
    result = sqrt(4.0, 0.1)
    assert isinstance(result, float)


def test_int_and_float_inputs_agree():
    assert sqrt(16, 1e-6) == sqrt(16.0, 1e-6)


def test_determinism_same_call_same_result():
    first = sqrt(2, 0.01)
    second = sqrt(2, 0.01)
    assert first == second


# ---------------------------------------------------------------------------
# Result is positive for valid inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 10, 1000])
def test_result_is_positive(x):
    assert sqrt(x, 0.01) > 0

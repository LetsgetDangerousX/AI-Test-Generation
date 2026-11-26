import math
import random

import pytest

from sqrt import sqrt


# --- Spec example -----------------------------------------------------------

def test_spec_example_exact_value():
    assert sqrt(2, 0.01) == 1.4166666666666665


# --- Exact results for perfect squares / trivially exact starts -------------

@pytest.mark.parametrize("x, eps, expected", [
    (4, 0.5, 2.0),     # initial guess 2.0 is already exact
    (4, 1e-9, 2.0),
    (1, 1.0, 0.5),     # initial guess 0.5 already within epsilon (0.75 <= 1.0)
    (2, 1.0, 1.0),     # boundary: |2 - 1.0**2| == 1.0 == epsilon, no iteration
    (2, 0.99, 1.5),    # one Newton step gives exactly 1.5
    (2, 0.5, 1.5),
    (2, 0.25, 1.5),    # boundary: |2 - 1.5**2| == 0.25 == epsilon, stop
])
def test_exact_results_at_boundaries(x, eps, expected):
    assert sqrt(x, eps) == expected


def test_returns_immediately_when_initial_guess_within_epsilon():
    # x/2 = 4.5 and |9 - 4.5**2| = 11.25, so eps=11.25 must return the guess.
    assert sqrt(9, 11.25) == 4.5


def test_iterates_when_epsilon_just_below_initial_error():
    # Same case with eps just below 11.25 must iterate and move away from 4.5.
    result = sqrt(9, 11.24)
    assert result != 4.5
    assert abs(result - 3.0) <= 11.24


def test_boundary_just_below_one_step_threshold_iterates():
    # eps slightly below 0.25 requires another Newton step beyond 1.5.
    assert sqrt(2, 0.24) != 1.5


# --- Output interval property: |result - sqrt(x)| <= epsilon ---------------

@pytest.mark.parametrize("x, eps", [
    (1, 1e-3),
    (1, 1e-9),
    (2, 0.01),
    (2, 1e-6),
    (2.5, 1e-8),
    (3, 0.1),
    (10, 1e-4),
    (100, 1e-6),
    (12345.678, 1e-5),
    (1e6, 1e-3),
    (1e10, 1e-3),
])
def test_result_lies_in_interval_around_true_sqrt(x, eps):
    result = sqrt(x, eps)
    true_value = math.sqrt(x)
    assert true_value - eps <= result <= true_value + eps


@pytest.mark.parametrize("x", [1, 2, 3, 4, 5, 7, 9, 16, 25, 50, 99, 1000])
def test_tight_epsilon_gives_close_approximation(x):
    result = sqrt(x, 1e-9)
    assert abs(result - math.sqrt(x)) <= 1e-9


@pytest.mark.parametrize("x", [2, 3, 10, 1000])
def test_very_tight_epsilon_still_converges(x):
    result = sqrt(x, 1e-12)
    assert abs(result - math.sqrt(x)) <= 1e-12


def test_randomized_inputs_with_fixed_seed():
    rng = random.Random(12345)
    eps = 1e-6
    for _ in range(50):
        x = rng.uniform(1.0, 1000.0)
        result = sqrt(x, eps)
        assert abs(result - math.sqrt(x)) <= eps


# --- Return type and determinism -------------------------------------------

@pytest.mark.parametrize("x, eps", [(4, 0.1), (2, 0.01), (1, 1e-6), (10, 1e-4)])
def test_returns_float_for_int_and_float_inputs(x, eps):
    assert isinstance(sqrt(x, eps), float)
    assert isinstance(sqrt(float(x), eps), float)


def test_int_and_float_inputs_agree():
    assert sqrt(2, 0.01) == sqrt(2.0, 0.01)
    assert sqrt(9, 1e-6) == sqrt(9.0, 1e-6)


def test_is_deterministic_across_calls():
    first = sqrt(7, 1e-7)
    second = sqrt(7, 1e-7)
    assert first == second


# --- Monotone-in-epsilon behaviour of the stopping rule --------------------

@pytest.mark.parametrize("x", [2, 5, 17])
def test_smaller_epsilon_never_yields_worse_bound(x):
    # Each returned value must satisfy its own epsilon bound, so tightening
    # epsilon must keep the error within the new (smaller) bound.
    for eps in (1e-1, 1e-3, 1e-5, 1e-7):
        assert abs(sqrt(x, eps) - math.sqrt(x)) <= eps


# --- Edge / boundary values of x and epsilon ------------------------------

def test_minimum_precondition_x_equals_one():
    result = sqrt(1, 1e-9)
    assert abs(result - 1.0) <= 1e-9


def test_large_epsilon_returns_initial_guess_for_large_x():
    # x/2 = 500000.0, error = |1e6 - 2.5e11| is huge, but with eps this big
    # the loop must still stop only when the condition is met; verify bound.
    x = 1e6
    eps = 1e6
    result = sqrt(x, eps)
    assert abs(result - math.sqrt(x)) <= eps


@pytest.mark.parametrize("eps", [1e-2, 1e-4, 1e-6])
def test_epsilon_scale_is_respected_for_x_equals_two(eps):
    result = sqrt(2, eps)
    assert abs(result - math.sqrt(2)) <= eps

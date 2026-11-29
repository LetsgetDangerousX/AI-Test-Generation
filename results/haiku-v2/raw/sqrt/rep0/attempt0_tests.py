import math

import pytest

from sqrt import sqrt


def assert_within_epsilon(x, epsilon, result):
    """Check the spec's output interval [sqrt(x) - eps, sqrt(x) + eps]."""
    root = math.sqrt(x)
    assert root - epsilon <= result <= root + epsilon


# --- Spec example -----------------------------------------------------------

def test_spec_example_sqrt_2_with_epsilon_0_01():
    assert sqrt(2, 0.01) == 1.4166666666666665


# --- Return type -------------------------------------------------------------

def test_returns_float_for_float_input():
    assert isinstance(sqrt(2.0, 0.01), float)


def test_returns_float_for_int_input():
    result = sqrt(4, 1.0)
    assert isinstance(result, float)
    assert result == 2.0


# --- Exact results where the initial guess is already exact -------------------

@pytest.mark.parametrize(
    "x, epsilon, expected",
    [
        (4, 1.0, 2.0),     # x/2 == 2 and 2**2 == 4 exactly
        (4, 0.5, 2.0),
        (16, 100.0, 8.0),  # x/2 == 8 and 8**2 == 64 is within eps=100? see below
    ],
)
def test_exact_result_when_initial_guess_satisfies_tolerance(x, epsilon, expected):
    # For x=4 the initial guess 2.0 already satisfies |x - a^2| <= eps (0 <= eps),
    # so the loop never runs and the exact value is returned.
    if x == 16:
        # 8**2 = 64, |16 - 64| = 48 <= 100, so the loop exits immediately.
        assert abs(x - (x / 2) ** 2) <= epsilon
    assert sqrt(x, epsilon) == expected


# --- Bound property across many inputs ----------------------------------------

@pytest.mark.parametrize("x", [1, 2, 3, 4, 5, 7, 10, 16, 25, 100, 144, 1000, 9999])
@pytest.mark.parametrize("epsilon", [1.0, 0.5, 0.01, 1e-6, 1e-9])
def test_result_lies_in_spec_interval(x, epsilon):
    result = sqrt(x, epsilon)
    assert_within_epsilon(x, epsilon, result)


# --- Loop exit condition on the output ----------------------------------------

@pytest.mark.parametrize("x", [1, 2, 3, 10, 50, 100, 1000])
@pytest.mark.parametrize("epsilon", [0.5, 0.01, 1e-6])
def test_output_satisfies_loop_exit_condition(x, epsilon):
    result = sqrt(x, epsilon)
    assert abs(x - result ** 2) <= epsilon


# --- Boundary values -----------------------------------------------------------

def test_lower_boundary_x_equals_one_small_epsilon():
    result = sqrt(1, 1e-9)
    assert abs(result - 1.0) <= 1e-9


def test_lower_boundary_x_equals_one_large_epsilon():
    # Initial guess 0.5 gives |1 - 0.25| = 0.75 <= 1, so it is returned directly.
    result = sqrt(1, 1.0)
    assert result == 0.5
    assert_within_epsilon(1, 1.0, result)


def test_large_epsilon_returns_early_and_is_not_exact():
    # With eps=50 the loop iterates a few times but stops well before convergence.
    result = sqrt(100, 50.0)
    assert result != 10.0
    assert_within_epsilon(100, 50.0, result)


def test_large_epsilon_is_not_just_initial_guess():
    # The initial guess x/2 = 50 should be refined, not returned as-is.
    result = sqrt(100, 50.0)
    assert result != 50.0


# --- Convergence behaviour -----------------------------------------------------

def test_tighter_epsilon_gives_result_closer_to_true_root():
    x = 10
    loose = sqrt(x, 0.5)
    tight = sqrt(x, 1e-9)
    assert abs(tight - math.sqrt(x)) <= abs(loose - math.sqrt(x))
    assert abs(tight - math.sqrt(x)) <= 1e-9


@pytest.mark.parametrize("x", [2, 9, 50, 999])
def test_error_shrinks_as_epsilon_shrinks(x):
    root = math.sqrt(x)
    errors = []
    for eps in [1.0, 0.1, 0.01, 1e-4, 1e-6, 1e-8]:
        result = sqrt(x, eps)
        errors.append(abs(result - root))
        assert errors[-1] <= eps
    # Final error is no larger than the first error.
    assert errors[-1] <= errors[0]


# --- Determinism ---------------------------------------------------------------

def test_repeated_calls_give_identical_results():
    first = sqrt(2, 0.01)
    second = sqrt(2, 0.01)
    assert first == second == 1.4166666666666665


# --- Perfect squares with tight tolerance --------------------------------------

@pytest.mark.parametrize("x", [4, 9, 16, 25, 36, 49, 64, 81, 100])
def test_perfect_square_close_to_integer_root(x):
    result = sqrt(x, 1e-9)
    assert abs(result - round(math.sqrt(x))) <= 1e-9

import math

import pytest

from sqrt import sqrt


def assert_within_tolerance(result, x, epsilon):
    expected = math.sqrt(x)
    assert expected - epsilon <= result <= expected + epsilon, (
        f"sqrt({x}, {epsilon}) = {result!r} is outside "
        f"[{expected - epsilon!r}, {expected + epsilon!r}]"
    )


# --- Spec example -----------------------------------------------------------

def test_spec_example_exact_value():
    assert sqrt(2, 0.01) == 1.4166666666666665


# --- Return type --------------------------------------------------------------

@pytest.mark.parametrize("x", [1, 2, 4, 10, 2.5, 1e6])
def test_returns_float(x):
    assert isinstance(sqrt(x, 0.01), float)


# --- Known exact results ------------------------------------------------------

def test_four_returns_exact_two():
    # Initial guess 4/2 = 2.0 squares exactly to 4, so no iteration is needed.
    assert sqrt(4, 1e-12) == 2.0


def test_four_returns_exact_two_for_large_epsilon():
    assert sqrt(4, 0.5) == 2.0


# --- Within-bounds property (spec output contract) ----------------------------

@pytest.mark.parametrize("x", [1, 1.5, 2, 3, 4, 5, 7.25, 10, 100, 12345.678])
@pytest.mark.parametrize("epsilon", [1e-3, 1e-6, 1e-9])
def test_result_within_epsilon_of_true_sqrt(x, epsilon):
    result = sqrt(x, epsilon)
    assert_within_tolerance(result, x, epsilon)


@pytest.mark.parametrize("epsilon", [1e-3, 1e-6])
def test_large_input_within_epsilon(epsilon):
    assert_within_tolerance(sqrt(1e6, epsilon), 1e6, epsilon)


@pytest.mark.parametrize("x", [1, 2, 3, 10, 50, 1000])
def test_residual_respects_epsilon(x):
    # The loop exits only when |x - approx**2| <= epsilon, so the
    # final residual must satisfy that bound.
    epsilon = 1e-6
    result = sqrt(x, epsilon)
    assert abs(x - result ** 2) <= epsilon


# --- Edge cases: x = 1 --------------------------------------------------------

def test_one_is_close_to_one():
    result = sqrt(1, 1e-9)
    assert_within_tolerance(result, 1, 1e-9)
    assert abs(result - 1.0) <= 1e-9


# --- Boundary behaviour of the stopping condition -----------------------------

def test_initial_guess_accepted_when_residual_equals_epsilon():
    # Initial guess for x=2 is 1.0; residual |2 - 1.0**2| = 1.0.
    # Loop condition is strict '>', so residual == epsilon stops immediately.
    assert sqrt(2, 1.0) == 1.0


def test_iteration_stops_when_residual_equals_epsilon():
    # After one Newton step, approx = 1.5; residual |2 - 2.25| = 0.25.
    # Residual equal to epsilon must stop the loop at 1.5.
    assert sqrt(2, 0.25) == 1.5


def test_iteration_continues_when_residual_just_exceeds_epsilon():
    # Residual 0.25 is greater than 0.24999, so another step is required.
    assert sqrt(2, 0.24999) == 1.4166666666666665


def test_large_epsilon_returns_initial_guess():
    # Initial guess for x=10 is 5.0; residual |10 - 25| = 15 <= 100.
    assert sqrt(10, 100) == 5.0


def test_very_large_epsilon_returns_initial_guess():
    # Initial guess for x=2 is 1.0; any epsilon >= 1.0 accepts it.
    assert sqrt(2, 10) == 1.0


# --- Precision ----------------------------------------------------------------

def test_tighter_epsilon_gives_more_accurate_result():
    coarse = sqrt(2, 1e-2)
    fine = sqrt(2, 1e-9)
    assert abs(fine - math.sqrt(2)) <= abs(coarse - math.sqrt(2)) + 1e-12
    assert abs(fine - math.sqrt(2)) <= 1e-9


def test_result_is_positive_for_valid_inputs():
    for x in [1, 2, 9, 100, 1e4]:
        assert sqrt(x, 1e-6) > 0

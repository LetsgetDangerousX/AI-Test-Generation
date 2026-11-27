import pytest

from get_factors import get_factors


def is_prime(p):
    """Trial-division primality check used only by the property tests."""
    if p < 2:
        return False
    d = 2
    while d * d <= p:
        if p % d == 0:
            return False
        d += 1
    return True


def product(values):
    result = 1
    for v in values:
        result *= v
    return result


# --- Spec examples -----------------------------------------------------------

def test_spec_example_one_returns_empty_list():
    assert get_factors(1) == []


def test_spec_example_100():
    assert get_factors(100) == [2, 2, 5, 5]


def test_spec_example_101_prime():
    assert get_factors(101) == [101]


# --- Return type -------------------------------------------------------------

def test_returns_list_for_composite():
    assert isinstance(get_factors(12), list)


def test_returns_list_for_one():
    assert isinstance(get_factors(1), list)


def test_returns_list_for_prime():
    assert isinstance(get_factors(13), list)


def test_elements_are_ints():
    assert all(type(f) is int for f in get_factors(360))


# --- Boundary values ---------------------------------------------------------

def test_smallest_input_one_gives_no_factors():
    assert get_factors(1) == []


def test_smallest_prime_two():
    assert get_factors(2) == [2]


def test_three_is_prime():
    assert get_factors(3) == [3]


def test_four_is_first_composite():
    assert get_factors(4) == [2, 2]


def test_five_is_prime_after_four():
    assert get_factors(5) == [5]


def test_six_is_first_squarefree_composite():
    assert get_factors(6) == [2, 3]


def test_deterministic_repeated_calls():
    assert get_factors(360) == get_factors(360)


def test_input_not_mutated_by_call():
    # Calling with a value must not change later results for the same value.
    first = get_factors(60)
    second = get_factors(60)
    first.append(999)
    assert second == [2, 2, 3, 5]
    assert get_factors(60) == [2, 2, 3, 5]


# --- Primes ------------------------------------------------------------------

@pytest.mark.parametrize(
    "p",
    [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 97, 101, 127, 997, 1009],
)
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


def test_large_prime_1000003():
    assert get_factors(1000003) == [1000003]


def test_largest_prime_below_million():
    assert get_factors(999983) == [999983]


# --- Prime powers (repetition) ----------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (4, [2, 2]),
        (8, [2, 2, 2]),
        (16, [2, 2, 2, 2]),
        (32, [2, 2, 2, 2, 2]),
        (9, [3, 3]),
        (27, [3, 3, 3]),
        (81, [3, 3, 3, 3]),
        (25, [5, 5]),
        (125, [5, 5, 5]),
        (49, [7, 7]),
        (343, [7, 7, 7]),
        (2401, [7, 7, 7, 7]),
        (121, [11, 11]),
        (169, [13, 13]),
        (1024, [2] * 10),
        (65536, [2] * 16),
        (3 ** 10, [3] * 10),
        (2 ** 20, [2] * 20),
    ],
)
def test_prime_powers(n, expected):
    assert get_factors(n) == expected


# --- Squares of primes near the sqrt boundary --------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (101 * 101, [101, 101]),
        (997 * 997, [997, 997]),
        (4 * 4 + 0, [2, 2, 2, 2]),
        (2 * 2 * 997, [2, 2, 997]),
        (3 * 997, [3, 997]),
        (2 * 1009, [2, 1009]),
    ],
)
def test_squares_and_large_factor_boundaries(n, expected):
    assert get_factors(n) == expected


# --- Composite numbers with mixed factors -----------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (10, [2, 5]),
        (12, [2, 2, 3]),
        (14, [2, 7]),
        (15, [3, 5]),
        (18, [2, 3, 3]),
        (20, [2, 2, 5]),
        (21, [3, 7]),
        (36, [2, 2, 3, 3]),
        (45, [3, 3, 5]),
        (60, [2, 2, 3, 5]),
        (875, [5, 5, 5, 7]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2310, [2, 3, 5, 7, 11]),
        (30030, [2, 3, 5, 7, 11, 13]),
        (1002001, [7, 7, 11, 11, 13, 13]),
        (248832, [2] * 10 + [3] * 5),
    ],
)
def test_composites_mixed_factors(n, expected):
    assert get_factors(n) == expected


def test_result_is_sorted_with_repetition():
    result = get_factors(2 * 3 * 3 * 5 * 7)
    assert result == [2, 3, 3, 5, 7]
    assert result == sorted(result)


def test_no_composite_factors_returned_for_36():
    assert get_factors(36) != [6, 6]
    assert get_factors(36) != [4, 9]
    assert get_factors(36) == [2, 2, 3, 3]


def test_no_composite_factors_returned_for_100():
    assert get_factors(100) != [10, 10]
    assert get_factors(100) != [4, 25]
    assert get_factors(100) == [2, 2, 5, 5]


def test_small_factor_appears_last_is_still_included():
    # Largest prime factor must not be dropped by an early return.
    assert get_factors(3 * 5 * 7 * 11) == [3, 5, 7, 11]


def test_large_prime_is_last_factor_not_dropped():
    assert get_factors(2 * 3 * 1009) == [2, 3, 1009]


# --- Larger values ----------------------------------------------------------

def test_product_of_two_large_primes():
    assert get_factors(999983 * 1000003) == [999983, 1000003]


def test_large_semiprime_with_small_factor():
    assert get_factors(2 * 999983) == [2, 999983]


def test_large_semiprime_with_small_factor_large_prime_second():
    assert get_factors(2 * 1000003) == [2, 1000003]


def test_square_of_large_prime():
    assert get_factors(999983 ** 2) == [999983, 999983]


# --- Property-style checks over a deterministic range ------------------------

def test_property_every_factor_is_prime_over_range():
    for n in range(2, 400):
        factors = get_factors(n)
        assert all(is_prime(f) for f in factors), (n, factors)


def test_property_factors_multiply_back_to_n_over_range():
    for n in range(2, 400):
        assert product(get_factors(n)) == n, n


def test_property_factors_sorted_nondecreasing_over_range():
    for n in range(1, 400):
        factors = get_factors(n)
        assert factors == sorted(factors), (n, factors)


def test_property_factors_are_ints_at_least_two_over_range():
    for n in range(2, 400):
        factors = get_factors(n)
        assert all(isinstance(f, int) and f >= 2 for f in factors), (n, factors)


def test_property_one_is_only_input_with_empty_result_over_range():
    for n in range(1, 400):
        assert (get_factors(n) == []) == (n == 1), n


def test_property_prime_iff_single_factor_equal_to_n_over_range():
    for n in range(2, 400):
        factors = get_factors(n)
        assert (len(factors) == 1 and factors[0] == n) == is_prime(n), n


# --- Multiplicity count ------------------------------------------------------

@pytest.mark.parametrize(
    "n, count",
    [
        (1, 0),
        (2, 1),
        (4, 2),
        (12, 3),
        (360, 6),
        (1024, 10),
        (2 ** 15, 15),
        (3 ** 7, 7),
        (30030, 6),
    ],
)
def test_multiplicity_count(n, count):
    assert len(get_factors(n)) == count

import pytest

from get_factors import get_factors


def is_prime(p):
    """Simple trial-division primality check used only by the property tests."""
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

def test_returns_list_type():
    assert isinstance(get_factors(12), list)


def test_one_returns_list_type():
    assert isinstance(get_factors(1), list)


# --- Boundary values ---------------------------------------------------------

def test_smallest_input_one_gives_no_factors():
    assert get_factors(1) == []


def test_smallest_prime_two():
    assert get_factors(2) == [2]


def test_three_is_prime():
    assert get_factors(3) == [3]


def test_four_is_first_composite_square_boundary():
    assert get_factors(4) == [2, 2]


# --- Primes ------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 97, 101, 997, 1009])
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


def test_large_prime_1000003():
    assert get_factors(1000003) == [1000003]


# --- Prime powers (repetition) ----------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (4, [2, 2]),
        (8, [2, 2, 2]),
        (16, [2, 2, 2, 2]),
        (9, [3, 3]),
        (27, [3, 3, 3]),
        (25, [5, 5]),
        (49, [7, 7]),
        (121, [11, 11]),
        (169, [13, 13]),
        (1024, [2] * 10),
        (3 ** 10, [3] * 10),
        (2 ** 20, [2] * 20),
    ],
)
def test_prime_powers(n, expected):
    assert get_factors(n) == expected


# --- Composite numbers with mixed factors -----------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3]),
        (10, [2, 5]),
        (12, [2, 2, 3]),
        (15, [3, 5]),
        (18, [2, 3, 3]),
        (20, [2, 2, 5]),
        (36, [2, 2, 3, 3]),
        (45, [3, 3, 5]),
        (60, [2, 2, 3, 5]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2310, [2, 3, 5, 7, 11]),
    ],
)
def test_composites_mixed_factors(n, expected):
    assert get_factors(n) == expected


def test_result_is_sorted_not_discovery_order():
    # Smallest-first discovery already sorts, but output must be sorted with repetition
    result = get_factors(2 * 3 * 3 * 5 * 7)
    assert result == [2, 3, 3, 5, 7]
    assert result == sorted(result)


def test_no_composite_factors_returned():
    # 36 must not be reported as [6, 6] or [4, 9]
    assert get_factors(36) != [6, 6]
    assert get_factors(36) != [4, 9]
    assert get_factors(36) == [2, 2, 3, 3]


# --- Larger values ----------------------------------------------------------

def test_product_of_two_large_primes():
    # 999983 and 1000003 are both prime
    assert get_factors(999983 * 1000003) == [999983, 1000003]


def test_large_semiprime_with_small_factor():
    assert get_factors(2 * 999983) == [2, 999983]


# --- Property-style checks over a range (deterministic) ---------------------

@pytest.mark.parametrize("n", range(2, 400))
def test_every_factor_is_prime(n):
    factors = get_factors(n)
    assert all(is_prime(f) for f in factors)


@pytest.mark.parametrize("n", range(2, 400))
def test_factors_multiply_back_to_n(n):
    assert product(get_factors(n)) == n


@pytest.mark.parametrize("n", range(1, 400))
def test_factors_sorted_nondecreasing(n):
    factors = get_factors(n)
    assert factors == sorted(factors)


@pytest.mark.parametrize("n", range(2, 400))
def test_factors_are_positive_ints(n):
    factors = get_factors(n)
    assert all(isinstance(f, int) and f >= 2 for f in factors)


# --- Count of prime factors with multiplicity ------------------------------

@pytest.mark.parametrize(
    "n, count",
    [
        (1, 0),
        (2, 1),
        (4, 2),
        (12, 3),
        (360, 6),
        (2 ** 15, 15),
        (3 ** 7, 7),
    ],
)
def test_multiplicity_count(n, count):
    assert len(get_factors(n)) == count

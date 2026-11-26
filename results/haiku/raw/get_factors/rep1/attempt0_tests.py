import math

import pytest

from get_factors import get_factors


def reference_factors(m):
    """Independent iterative oracle for prime factorization (for m >= 1)."""
    result = []
    d = 2
    while d * d <= m:
        while m % d == 0:
            result.append(d)
            m //= d
        d += 1
    if m > 1:
        result.append(m)
    return result


def is_prime(p):
    if p < 2:
        return False
    d = 2
    while d * d <= p:
        if p % d == 0:
            return False
        d += 1
    return True


# --- Spec examples -----------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (1, []),
        (2, [2]),
        (3, [3]),
        (4, [2, 2]),
        (100, [2, 2, 5, 5]),
        (101, [101]),
    ],
)
def test_spec_examples(n, expected):
    assert get_factors(n) == expected


def test_one_returns_empty_list():
    assert get_factors(1) == []


def test_one_returns_list_type():
    assert isinstance(get_factors(1), list)


# --- Primes ------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 997, 7919])
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


def test_large_prime_returns_itself():
    assert get_factors(1000003) == [1000003]


# --- Perfect squares of primes (sqrt boundary) -------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 19, 31])
def test_square_of_prime(p):
    assert get_factors(p * p) == [p, p]


def test_square_of_large_prime_boundary():
    p = 999983
    assert get_factors(p * p) == [p, p]


# --- Prime powers ------------------------------------------------------------

@pytest.mark.parametrize(
    "p, k",
    [(2, 3), (2, 10), (3, 5), (5, 4), (7, 3)],
)
def test_prime_power(p, k):
    assert get_factors(p ** k) == [p] * k


def test_large_power_of_two():
    assert get_factors(2 ** 20) == [2] * 20


# --- Composites with distinct and mixed primes -------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3]),
        (12, [2, 2, 3]),
        (30, [2, 3, 5]),
        (210, [2, 3, 5, 7]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2 ** 5 * 3 ** 3, [2, 2, 2, 2, 2, 3, 3, 3]),
    ],
)
def test_composite_factorization(n, expected):
    assert get_factors(n) == expected


def test_large_semiprime():
    # 1009 and 999983 are both prime
    assert get_factors(1009 * 999983) == [1009, 999983]


# --- Structural properties ---------------------------------------------------

@pytest.mark.parametrize("n", list(range(1, 300)))
def test_product_of_factors_equals_n(n):
    factors = get_factors(n)
    assert math.prod(factors) == n


@pytest.mark.parametrize("n", list(range(2, 300)))
def test_all_factors_are_prime(n):
    for f in get_factors(n):
        assert is_prime(f), f"{f} is not prime (factors of {n})"


@pytest.mark.parametrize("n", list(range(1, 300)))
def test_factors_are_sorted(n):
    factors = get_factors(n)
    assert factors == sorted(factors)


@pytest.mark.parametrize("n", list(range(1, 500)))
def test_matches_reference_oracle(n):
    assert get_factors(n) == reference_factors(n)


def test_elements_are_ints():
    for f in get_factors(360):
        assert type(f) is int


def test_returns_list_for_composite():
    result = get_factors(84)
    assert isinstance(result, list)
    assert result == [2, 2, 3, 7]


# --- Error conditions (outside stated precondition types) --------------------

@pytest.mark.parametrize("bad", ["12", None, [12]])
def test_non_numeric_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        get_factors(bad)

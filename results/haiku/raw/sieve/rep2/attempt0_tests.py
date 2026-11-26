import pytest

from sieve import sieve


def _reference_primes(n):
    """Independent Sieve of Eratosthenes used as an oracle."""
    if n < 2:
        return []
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = 0
    is_prime[1] = 0
    i = 2
    while i * i <= n:
        if is_prime[i]:
            is_prime[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
        i += 1
    return [k for k in range(n + 1) if is_prime[k]]


# --- Normal cases -----------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (2, [2]),
        (3, [2, 3]),
        (4, [2, 3]),
        (5, [2, 3, 5]),
        (6, [2, 3, 5]),
        (7, [2, 3, 5, 7]),
        (10, [2, 3, 5, 7]),
        (11, [2, 3, 5, 7, 11]),
        (20, [2, 3, 5, 7, 11, 13, 17, 19]),
        (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
    ],
)
def test_small_exact_results(n, expected):
    assert sieve(n) == expected


def test_matches_reference_for_all_values_up_to_500():
    for n in range(0, 501):
        assert sieve(n) == _reference_primes(n), f"mismatch at max={n}"


# --- Boundary values --------------------------------------------------------

@pytest.mark.parametrize("n", [0, 1])
def test_no_primes_below_two(n):
    assert sieve(n) == []


def test_smallest_boundary_includes_two():
    assert sieve(2) == [2]


def test_upper_bound_prime_is_included():
    result = sieve(13)
    assert result[-1] == 13
    assert 13 in result


def test_upper_bound_composite_is_excluded():
    result = sieve(12)
    assert result[-1] == 11
    assert 12 not in result


@pytest.mark.parametrize("prime", [2, 3, 5, 7, 11, 13, 97, 101, 997])
def test_prime_upper_bound_is_last_element(prime):
    result = sieve(prime)
    assert result[-1] == prime


@pytest.mark.parametrize("composite", [4, 6, 8, 9, 10, 15, 25, 49, 100])
def test_composite_upper_bound_not_in_result(composite):
    result = sieve(composite)
    assert composite not in result
    assert all(p < composite for p in result)


def test_square_of_prime_excluded():
    assert 49 not in sieve(49)
    assert 7 in sieve(49)


def test_carmichael_number_not_treated_as_prime():
    # 561 = 3 * 11 * 17 is a Fermat pseudoprime but not prime.
    assert 561 not in sieve(561)
    assert 557 in sieve(561)


# --- Known counts (pi(x)) and known last primes ----------------------------

@pytest.mark.parametrize(
    "n, count, last",
    [
        (100, 25, 97),
        (1000, 168, 997),
        (10000, 1229, 9973),
    ],
)
def test_known_prime_counts_and_last_prime(n, count, last):
    result = sieve(n)
    assert len(result) == count
    assert result[-1] == last


def test_large_bound_matches_reference():
    assert sieve(10000) == _reference_primes(10000)


# --- Structural properties --------------------------------------------------

def test_returns_list():
    assert isinstance(sieve(50), list)


def test_all_elements_are_ints():
    assert all(type(p) is int for p in sieve(200))


def test_result_is_strictly_increasing():
    result = sieve(1000)
    assert all(a < b for a, b in zip(result, result[1:]))


def test_no_duplicates():
    result = sieve(1000)
    assert len(result) == len(set(result))


def test_all_elements_within_bounds():
    result = sieve(500)
    assert all(2 <= p <= 500 for p in result)


def test_calling_twice_gives_same_result():
    assert sieve(300) == sieve(300)


def test_separate_calls_return_independent_lists():
    first = sieve(30)
    first.append(999)
    assert sieve(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_keyword_argument_named_max():
    assert sieve(max=10) == [2, 3, 5, 7]


# --- Error conditions -------------------------------------------------------

@pytest.mark.parametrize("bad", [2.0, 10.5, "10", None])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sieve(bad)

import pytest

from sieve import sieve


def reference_primes(limit):
    """Independent reference: classic bytearray Sieve of Eratosthenes."""
    if limit < 2:
        return []
    flags = bytearray([1]) * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    i = 2
    while i * i <= limit:
        if flags[i]:
            flags[i * i :: i] = bytearray(len(range(i * i, limit + 1, i)))
        i += 1
    return [n for n in range(limit + 1) if flags[n]]


def is_prime_trial(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


# ---------- Exact known values ----------

@pytest.mark.parametrize(
    "limit, expected",
    [
        (2, [2]),
        (3, [2, 3]),
        (4, [2, 3]),
        (5, [2, 3, 5]),
        (6, [2, 3, 5]),
        (7, [2, 3, 5, 7]),
        (8, [2, 3, 5, 7]),
        (9, [2, 3, 5, 7]),
        (10, [2, 3, 5, 7]),
        (11, [2, 3, 5, 7, 11]),
        (12, [2, 3, 5, 7, 11]),
        (13, [2, 3, 5, 7, 11, 13]),
        (20, [2, 3, 5, 7, 11, 13, 17, 19]),
        (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
    ],
)
def test_exact_small_outputs(limit, expected):
    assert sieve(limit) == expected


def test_primes_up_to_50_exact():
    assert sieve(50) == [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
        31, 37, 41, 43, 47,
    ]


def test_primes_up_to_100_exact():
    assert sieve(100) == [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
        31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
        73, 79, 83, 89, 97,
    ]


# ---------- Boundary values ----------

@pytest.mark.parametrize("limit", [0, 1])
def test_limit_below_two_returns_empty(limit):
    assert sieve(limit) == []


def test_limit_two_is_smallest_nonempty():
    assert sieve(2) == [2]


@pytest.mark.parametrize("prime", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 97, 101])
def test_upper_bound_is_inclusive_when_max_is_prime(prime):
    result = sieve(prime)
    assert result[-1] == prime
    assert result == reference_primes(prime)


@pytest.mark.parametrize(
    "composite, previous_prime",
    [(4, 3), (6, 5), (8, 7), (10, 7), (12, 11), (14, 13), (16, 13), (100, 97)],
)
def test_composite_max_excludes_itself(composite, previous_prime):
    result = sieve(composite)
    assert result[-1] == previous_prime
    assert composite not in result


@pytest.mark.parametrize("limit", [4, 9, 25, 49, 121, 169])
def test_perfect_squares_are_excluded(limit):
    assert limit not in sieve(limit)


def test_carmichael_number_561_excluded():
    result = sieve(600)
    assert 561 not in result
    assert 563 in result


# ---------- Known counts (prime-counting function) ----------

@pytest.mark.parametrize(
    "limit, count",
    [(10, 4), (100, 25), (1000, 168), (10000, 1229)],
)
def test_prime_counts(limit, count):
    assert len(sieve(limit)) == count


def test_last_prime_below_1000():
    assert sieve(1000)[-1] == 997


def test_last_prime_below_10000():
    assert sieve(10000)[-1] == 9973


# ---------- Structural properties ----------

@pytest.mark.parametrize("limit", [2, 10, 97, 500, 2000])
def test_output_is_strictly_increasing(limit):
    result = sieve(limit)
    assert all(a < b for a, b in zip(result, result[1:]))


@pytest.mark.parametrize("limit", [2, 10, 97, 500, 2000])
def test_all_elements_are_prime(limit):
    assert all(is_prime_trial(p) for p in sieve(limit))


@pytest.mark.parametrize("limit", [2, 10, 97, 500, 2000])
def test_no_primes_are_missing(limit):
    result = set(sieve(limit))
    for n in range(2, limit + 1):
        if is_prime_trial(n):
            assert n in result, f"prime {n} missing for limit {limit}"


@pytest.mark.parametrize("limit", list(range(0, 151)))
def test_matches_reference_for_every_limit_up_to_150(limit):
    assert sieve(limit) == reference_primes(limit)


@pytest.mark.parametrize("limit", [500, 1234, 2000, 5000])
def test_matches_reference_for_larger_limits(limit):
    assert sieve(limit) == reference_primes(limit)


def test_result_is_prefix_monotone():
    small = sieve(200)
    large = sieve(500)
    assert large[: len(small)] == small


def test_returns_list_of_ints():
    result = sieve(50)
    assert isinstance(result, list)
    assert all(type(p) is int for p in result)


def test_each_call_returns_fresh_list():
    first = sieve(30)
    first.append(999)
    second = sieve(30)
    assert second == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert second is not first


def test_keyword_argument_max_works():
    assert sieve(max=10) == [2, 3, 5, 7]


def test_repeated_calls_are_deterministic():
    assert sieve(300) == sieve(300)

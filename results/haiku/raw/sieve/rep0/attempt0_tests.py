import pytest

from sieve import sieve


def _is_prime_reference(n):
    """Trial-division primality check used as an independent oracle."""
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def _reference_primes(limit):
    return [n for n in range(2, limit + 1) if _is_prime_reference(n)]


# ---------- Return type ----------

def test_returns_list_type():
    assert isinstance(sieve(10), list)


def test_returns_new_list_each_call():
    a = sieve(20)
    b = sieve(20)
    assert a == b
    assert a is not b


# ---------- Edge cases: no primes ----------

@pytest.mark.parametrize("n", [0, 1, -1, -10])
def test_no_primes_at_or_below_one(n):
    assert sieve(n) == []


# ---------- Smallest boundaries ----------

def test_max_two_returns_only_two():
    assert sieve(2) == [2]


def test_max_three_includes_three():
    assert sieve(3) == [2, 3]


def test_max_four_excludes_composite_four():
    assert sieve(4) == [2, 3]


def test_max_five_includes_five():
    assert sieve(5) == [2, 3, 5]


# ---------- Inclusive upper bound ----------

@pytest.mark.parametrize(
    "n, expected",
    [
        (7, [2, 3, 5, 7]),
        (11, [2, 3, 5, 7, 11]),
        (13, [2, 3, 5, 7, 11, 13]),
        (17, [2, 3, 5, 7, 11, 13, 17]),
    ],
)
def test_prime_max_is_included(n, expected):
    assert sieve(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3, 5]),
        (8, [2, 3, 5, 7]),
        (9, [2, 3, 5, 7]),
        (10, [2, 3, 5, 7]),
        (12, [2, 3, 5, 7, 11]),
        (14, [2, 3, 5, 7, 11, 13]),
    ],
)
def test_composite_max_is_excluded(n, expected):
    assert sieve(n) == expected


# ---------- Known values ----------

def test_first_ten_primes_up_to_29():
    assert sieve(29) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_up_to_30():
    assert sieve(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_up_to_100_exact():
    assert sieve(100) == [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
        53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
    ]


def test_up_to_100_has_25_primes():
    assert len(sieve(100)) == 25


def test_up_to_1000_has_168_primes():
    assert len(sieve(1000)) == 168


def test_up_to_1000_last_prime_is_997():
    assert sieve(1000)[-1] == 997


# ---------- Structural properties ----------

@pytest.mark.parametrize("n", [2, 3, 10, 50, 97, 200, 500])
def test_every_element_is_prime(n):
    for p in sieve(n):
        assert _is_prime_reference(p), f"{p} reported as prime for max={n}"


@pytest.mark.parametrize("n", [2, 3, 10, 50, 97, 200, 500])
def test_result_is_strictly_increasing(n):
    result = sieve(n)
    assert all(a < b for a, b in zip(result, result[1:]))


@pytest.mark.parametrize("n", [2, 3, 10, 50, 97, 200, 500])
def test_no_duplicates(n):
    result = sieve(n)
    assert len(result) == len(set(result))


@pytest.mark.parametrize("n", [2, 3, 10, 50, 97, 200, 500])
def test_all_values_within_bounds(n):
    result = sieve(n)
    assert all(2 <= p <= n for p in result)


@pytest.mark.parametrize("n", [2, 3, 4, 10, 25, 50, 97, 150, 300, 500])
def test_matches_reference_for_range(n):
    assert sieve(n) == _reference_primes(n)


def test_two_is_always_first_when_present():
    assert sieve(50)[0] == 2


def test_no_even_primes_except_two():
    result = sieve(500)
    assert [p for p in result if p % 2 == 0] == [2]


def test_last_element_is_largest_prime_not_exceeding_max():
    assert sieve(96)[-1] == 89
    assert sieve(97)[-1] == 97


def test_monotonic_growth_as_max_increases():
    previous = []
    for n in range(0, 60):
        current = sieve(n)
        assert len(current) >= len(previous)
        assert current[: len(previous)] == previous
        previous = current


def test_increment_adds_only_max_when_prime():
    for n in range(2, 60):
        before = sieve(n - 1)
        after = sieve(n)
        if _is_prime_reference(n):
            assert after == before + [n]
        else:
            assert after == before


# ---------- Error conditions ----------

@pytest.mark.parametrize("bad", ["10", "", 10.0, 2.5, None, [10]])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sieve(bad)


def test_missing_argument_raises_type_error():
    with pytest.raises(TypeError):
        sieve()

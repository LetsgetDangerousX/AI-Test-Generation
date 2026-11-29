import pytest

from sieve import sieve


def _is_prime_reference(n):
    """Independent trial-division primality check used as an oracle."""
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def _primes_up_to_reference(limit):
    return [n for n in range(2, limit + 1) if _is_prime_reference(n)]


# ---------- Explicit small cases ----------

@pytest.mark.parametrize(
    "max_value, expected",
    [
        (2, [2]),
        (3, [2, 3]),
        (4, [2, 3]),
        (5, [2, 3, 5]),
        (6, [2, 3, 5]),
        (7, [2, 3, 5, 7]),
        (8, [2, 3, 5, 7]),
        (10, [2, 3, 5, 7]),
        (11, [2, 3, 5, 7, 11]),
        (12, [2, 3, 5, 7, 11]),
        (13, [2, 3, 5, 7, 11, 13]),
        (20, [2, 3, 5, 7, 11, 13, 17, 19]),
        (30, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
    ],
)
def test_explicit_small_values(max_value, expected):
    assert sieve(max_value) == expected


# ---------- Edge cases: values below the first prime ----------

@pytest.mark.parametrize("max_value", [0, 1, -1, -2, -10, -1000])
def test_no_primes_at_or_below_one(max_value):
    assert sieve(max_value) == []


def test_negative_large_value_returns_empty():
    assert sieve(-123456) == []


# ---------- Boundary values: inclusive upper bound ----------

@pytest.mark.parametrize("prime", [2, 3, 5, 7, 11, 13, 97, 101, 997])
def test_prime_max_is_included(prime):
    result = sieve(prime)
    assert result[-1] == prime
    assert prime in result


@pytest.mark.parametrize("prime", [3, 5, 7, 11, 13, 97, 101, 997])
def test_prime_max_excluded_from_one_below(prime):
    result = sieve(prime - 1)
    assert prime not in result
    assert all(p < prime for p in result)


@pytest.mark.parametrize("composite", [4, 6, 8, 9, 10, 15, 25, 49, 100, 121])
def test_composite_max_not_in_result(composite):
    result = sieve(composite)
    assert composite not in result
    assert all(_is_prime_reference(p) for p in result)


@pytest.mark.parametrize("square", [4, 9, 25, 49, 121, 169])
def test_perfect_squares_are_excluded(square):
    assert square not in sieve(square)


# ---------- Known counts and known last elements ----------

@pytest.mark.parametrize(
    "max_value, expected_count",
    [
        (10, 4),
        (100, 25),
        (1000, 168),
        (10000, 1229),
    ],
)
def test_known_prime_counts(max_value, expected_count):
    assert len(sieve(max_value)) == expected_count


def test_largest_prime_below_1000():
    assert sieve(1000)[-1] == 997


def test_largest_prime_below_10000():
    assert sieve(10000)[-1] == 9973


def test_first_hundred_primes_end_at_541():
    result = sieve(541)
    assert len(result) == 100
    assert result[-1] == 541


# ---------- Full comparison against reference oracle ----------

@pytest.mark.parametrize("max_value", list(range(0, 201)))
def test_matches_reference_for_every_value_up_to_200(max_value):
    assert sieve(max_value) == _primes_up_to_reference(max_value)


@pytest.mark.parametrize("max_value", [500, 1000, 2000, 5000])
def test_matches_reference_for_larger_values(max_value):
    assert sieve(max_value) == _primes_up_to_reference(max_value)


# ---------- Structural properties ----------

@pytest.mark.parametrize("max_value", [2, 10, 50, 100, 500, 1000])
def test_result_is_strictly_increasing(max_value):
    result = sieve(max_value)
    assert all(a < b for a, b in zip(result, result[1:]))


@pytest.mark.parametrize("max_value", [2, 10, 50, 100, 500, 1000])
def test_result_has_no_duplicates(max_value):
    result = sieve(max_value)
    assert len(result) == len(set(result))


@pytest.mark.parametrize("max_value", [2, 10, 50, 100, 500, 1000])
def test_every_element_is_prime(max_value):
    assert all(_is_prime_reference(p) for p in sieve(max_value))


@pytest.mark.parametrize("max_value", [2, 10, 50, 100, 500, 1000])
def test_every_prime_up_to_max_is_present(max_value):
    result = set(sieve(max_value))
    for n in range(2, max_value + 1):
        if _is_prime_reference(n):
            assert n in result


def test_all_elements_within_bound():
    result = sieve(200)
    assert all(2 <= p <= 200 for p in result)


def test_prefix_consistency_across_bounds():
    full = sieve(60)
    for n in range(0, 61):
        assert sieve(n) == [p for p in full if p <= n]


def test_only_two_is_even_prime():
    result = sieve(1000)
    assert [p for p in result if p % 2 == 0] == [2]


def test_no_element_divisible_by_smaller_prime():
    result = sieve(500)
    for i, p in enumerate(result):
        for q in result[:i]:
            assert p % q != 0


# ---------- Return type and independence of calls ----------

def test_returns_list_type():
    assert isinstance(sieve(10), list)


def test_returns_list_for_empty_case():
    result = sieve(1)
    assert isinstance(result, list)
    assert result == []


def test_each_call_returns_fresh_list():
    first = sieve(20)
    first.append(999)
    second = sieve(20)
    assert second == [2, 3, 5, 7, 11, 13, 17, 19]
    assert second is not first


def test_repeated_calls_are_deterministic():
    assert sieve(300) == sieve(300)


# ---------- Error conditions ----------

@pytest.mark.parametrize("bad_value", ["10", "", None, 10.0, [10], (10,)])
def test_non_integer_input_raises_type_error(bad_value):
    with pytest.raises(TypeError):
        sieve(bad_value)


def test_no_arguments_raises_type_error():
    with pytest.raises(TypeError):
        sieve()


def test_too_many_arguments_raises_type_error():
    with pytest.raises(TypeError):
        sieve(10, 20)

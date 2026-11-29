import pytest

from sieve import sieve


PRIMES_UNDER_100 = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
    53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
]


@pytest.mark.parametrize(
    "limit, expected",
    [
        (1, []),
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
def test_small_limits(limit, expected):
    assert sieve(limit) == expected


@pytest.mark.parametrize("square", [4, 9, 25, 49, 121, 169, 289, 361, 529, 841, 961])
def test_prime_square_as_upper_bound_is_excluded(square):
    result = sieve(square)
    assert square not in result


@pytest.mark.parametrize("prime", [2, 3, 17, 97, 101, 541, 997, 7919])
def test_prime_upper_bound_is_included_last(prime):
    assert sieve(prime)[-1] == prime


@pytest.mark.parametrize("prime", [3, 17, 97, 101, 541, 997])
def test_one_below_prime_excludes_it(prime):
    assert prime not in sieve(prime - 1)


def test_primes_up_to_100():
    assert sieve(100) == PRIMES_UNDER_100


@pytest.mark.parametrize(
    "limit, count, largest",
    [
        (100, 25, 97),
        (1000, 168, 997),
        (5000, 669, 4999),
        (10000, 1229, 9973),
    ],
)
def test_prime_count_and_largest(limit, count, largest):
    result = sieve(limit)
    assert len(result) == count
    assert result[-1] == largest


def test_matches_trial_division_for_every_limit_up_to_300():
    def is_prime(n):
        return n >= 2 and all(n % d != 0 for d in range(2, n))

    expected = []
    for limit in range(1, 301):
        if is_prime(limit):
            expected.append(limit)
        assert sieve(limit) == expected


def test_result_is_a_list():
    assert isinstance(sieve(10), list)


def test_empty_result_is_a_list():
    assert isinstance(sieve(1), list)


def test_elements_are_ints():
    assert all(type(p) is int for p in sieve(50))


def test_result_is_strictly_increasing():
    result = sieve(500)
    assert all(a < b for a, b in zip(result, result[1:]))


def test_repeated_calls_give_same_result():
    first = sieve(30)
    second = sieve(30)
    assert first == second == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_mutating_result_does_not_affect_later_calls():
    first = sieve(10)
    first.append(999)
    first.remove(2)
    assert sieve(10) == [2, 3, 5, 7]


def test_smaller_call_after_larger_call():
    sieve(100)
    assert sieve(10) == [2, 3, 5, 7]


@pytest.mark.parametrize("limit", [0, -1, -10])
def test_limits_below_two_give_empty_list(limit):
    assert sieve(limit) == []


@pytest.mark.parametrize("bad", [None, "10", 10.5])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sieve(bad)

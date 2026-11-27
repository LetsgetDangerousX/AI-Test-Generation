import pytest

from sieve import sieve


PRIMES_UP_TO_100 = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
    31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97,
]


def is_prime_by_trial_division(n):
    return n >= 2 and all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))


@pytest.mark.parametrize(
    "upper, expected",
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
def test_small_bounds(upper, expected):
    assert sieve(upper) == expected


@pytest.mark.parametrize(
    "square, largest_prime_below",
    [
        (4, 3),
        (9, 7),
        (25, 23),
        (49, 47),
        (121, 113),
        (169, 167),
        (289, 283),
        (961, 953),
    ],
)
def test_prime_squares_are_excluded(square, largest_prime_below):
    result = sieve(square)
    assert square not in result
    assert result[-1] == largest_prime_below


@pytest.mark.parametrize("prime", [2, 3, 17, 97, 101, 541, 997, 7919])
def test_prime_upper_bound_is_included(prime):
    assert sieve(prime)[-1] == prime


@pytest.mark.parametrize("prime", [3, 17, 97, 101, 541, 997])
def test_bound_just_below_prime_excludes_it(prime):
    assert prime not in sieve(prime - 1)


def test_primes_up_to_100():
    assert sieve(100) == PRIMES_UP_TO_100


@pytest.mark.parametrize("composite", [15, 21, 35, 77, 91])
def test_semiprimes_are_excluded(composite):
    assert composite not in sieve(100)


@pytest.mark.parametrize(
    "upper, count, last",
    [
        (200, 46, 199),
        (1000, 168, 997),
        (7919, 1000, 7919),
        (10000, 1229, 9973),
    ],
)
def test_larger_bounds_count_and_last(upper, count, last):
    result = sieve(upper)
    assert len(result) == count
    assert result[-1] == last


def test_matches_trial_division_for_every_bound_up_to_200():
    for upper in range(1, 201):
        expected = [n for n in range(2, upper + 1) if is_prime_by_trial_division(n)]
        assert sieve(upper) == expected, upper


def test_matches_trial_division_up_to_3000():
    expected = [n for n in range(2, 3001) if is_prime_by_trial_division(n)]
    assert sieve(3000) == expected


def test_result_is_a_list_of_ints():
    result = sieve(50)
    assert isinstance(result, list)
    assert all(type(p) is int for p in result)


def test_result_is_strictly_increasing():
    result = sieve(500)
    assert all(a < b for a, b in zip(result, result[1:]))


def test_repeated_calls_give_same_result():
    assert sieve(30) == sieve(30)


def test_mutating_result_does_not_affect_later_calls():
    first = sieve(10)
    first.append(999)
    first.remove(2)
    assert sieve(10) == [2, 3, 5, 7]


def test_smaller_call_after_larger_call_is_independent():
    sieve(100)
    assert sieve(10) == [2, 3, 5, 7]


@pytest.mark.parametrize("bad", ["10", None, 10.5, [10]])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sieve(bad)

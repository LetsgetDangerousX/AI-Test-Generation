import pytest

from sieve import sieve

PRIMES_UP_TO_100 = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
    31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97,
]


def reference_primes(limit):
    """Independent oracle using trial division up to the square root."""
    return [
        n for n in range(2, limit + 1)
        if all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))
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


def test_primes_up_to_100():
    assert sieve(100) == PRIMES_UP_TO_100


@pytest.mark.parametrize("prime", [2, 3, 5, 17, 97, 101, 997, 7919])
def test_prime_upper_bound_is_included(prime):
    assert sieve(prime)[-1] == prime


@pytest.mark.parametrize(
    "prime, previous_prime",
    [
        (3, 2),
        (5, 3),
        (17, 13),
        (97, 89),
        (101, 97),
        (997, 991),
        (7919, 7907),
    ],
)
def test_prime_just_above_bound_is_excluded(prime, previous_prime):
    result = sieve(prime - 1)
    assert prime not in result
    assert result[-1] == previous_prime


@pytest.mark.parametrize("square", [4, 9, 25, 49, 121, 169, 289, 361, 529, 961])
def test_prime_square_upper_bound_is_excluded(square):
    assert square not in sieve(square)


@pytest.mark.parametrize("composite", [15, 21, 35, 77, 91, 143, 221, 323, 899])
def test_semiprime_upper_bound_is_excluded(composite):
    assert composite not in sieve(composite)


@pytest.mark.parametrize("limit", list(range(1, 201)))
def test_matches_reference_for_every_small_limit(limit):
    assert sieve(limit) == reference_primes(limit)


@pytest.mark.parametrize(
    "limit, count, largest",
    [
        (100, 25, 97),
        (1000, 168, 997),
        (10000, 1229, 9973),
    ],
)
def test_known_prime_counts(limit, count, largest):
    result = sieve(limit)
    assert len(result) == count
    assert result[0] == 2
    assert result[-1] == largest


def test_large_limit_exact_contents():
    assert sieve(5000) == reference_primes(5000)


def test_result_is_strictly_increasing_without_duplicates():
    result = sieve(1000)
    assert all(a < b for a, b in zip(result, result[1:]))


def test_returns_list_of_ints():
    result = sieve(50)
    assert isinstance(result, list)
    assert all(type(p) is int for p in result)


def test_limit_one_returns_empty_list():
    result = sieve(1)
    assert isinstance(result, list)
    assert result == []


def test_repeated_calls_give_same_result():
    first = sieve(30)
    second = sieve(30)
    assert first == second == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_mutating_result_does_not_affect_later_calls():
    first = sieve(10)
    first.append(999)
    first.remove(2)
    assert sieve(10) == [2, 3, 5, 7]


def test_smaller_call_after_larger_call_is_independent():
    sieve(100)
    assert sieve(10) == [2, 3, 5, 7]


@pytest.mark.parametrize("bad_input", [None, "10", 10.5, 10.0, [10]])
def test_non_integer_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        sieve(bad_input)


def test_missing_argument_raises_type_error():
    with pytest.raises(TypeError):
        sieve()

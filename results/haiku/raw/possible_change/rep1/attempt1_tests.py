import pytest

from possible_change import possible_change


# Spec example
def test_spec_example_returns_four():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_spec_example_return_type_is_int():
    result = possible_change([1, 5, 10, 25], 11)
    assert type(result) is int


# Base case: total == 0 has exactly one way (use no coins)
@pytest.mark.parametrize("coins", [[1], [1, 5, 10, 25], [2, 3], [7]])
def test_zero_total_has_one_way(coins):
    assert possible_change(coins, 0) == 1


def test_zero_total_with_no_coins_is_one():
    assert possible_change([], 0) == 1


def test_zero_total_with_empty_tuple_is_one():
    assert possible_change((), 0) == 1


# Negative totals are impossible
@pytest.mark.parametrize("coins", [[1], [1, 5, 10, 25], [2, 3], [7]])
def test_negative_total_has_zero_ways(coins):
    assert possible_change(coins, -1) == 0


@pytest.mark.parametrize("total", [-1, -5, -100])
def test_negative_total_with_no_coins_is_zero(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize("total", [-1, -2, -25])
def test_large_negative_total_is_zero_for_many_coins(total):
    assert possible_change([1, 2, 5, 10, 25], total) == 0


# No coins and positive total: impossible
@pytest.mark.parametrize("total", [1, 2, 11, 100])
def test_positive_total_with_no_coins_is_zero(total):
    assert possible_change([], total) == 0


# Single coin denomination
@pytest.mark.parametrize("total", [0, 1, 2, 3, 10, 50])
def test_single_coin_one_always_one_way(total):
    assert possible_change([1], total) == 1


@pytest.mark.parametrize(
    "total, expected",
    [
        (0, 1),
        (1, 0),
        (2, 1),
        (3, 0),
        (4, 1),
        (7, 0),
        (8, 1),
    ],
)
def test_single_coin_two(total, expected):
    assert possible_change([2], total) == expected


def test_single_coin_equal_to_total_is_one():
    assert possible_change([25], 25) == 1


def test_single_coin_larger_than_total_is_zero():
    assert possible_change([25], 24) == 0


@pytest.mark.parametrize("coin, total", [(3, 9), (5, 25), (7, 49)])
def test_single_coin_exact_multiple_is_one(coin, total):
    assert possible_change([coin], total) == 1


@pytest.mark.parametrize("coin, total", [(3, 10), (5, 26), (7, 50)])
def test_single_coin_non_multiple_is_zero(coin, total):
    assert possible_change([coin], total) == 0


# Coins larger than total should not contribute
def test_coin_larger_than_total_is_ignored():
    assert possible_change([1, 5, 10, 25, 100], 11) == 4


def test_all_coins_larger_than_total_is_zero():
    assert possible_change([5, 10, 25], 4) == 0


# Multisets, not ordered sequences: [1,2] total 3 is {1,2} and {1,1,1}
def test_counts_multisets_not_permutations():
    assert possible_change([1, 2], 3) == 2


@pytest.mark.parametrize(
    "total, expected",
    [
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 2),
        (4, 3),
        (5, 3),
        (6, 4),
        (10, 6),
    ],
)
def test_coins_one_and_two(total, expected):
    # Equals floor(total / 2) + 1
    assert possible_change([1, 2], total) == expected


def test_coins_one_and_two_large_total():
    assert possible_change([1, 2], 100) == 51


def test_coins_one_and_two_odd_large_total():
    assert possible_change([1, 2], 99) == 50


def test_coins_one_only_long_recursion():
    assert possible_change([1], 200) == 1


# Partitions into parts of size at most 3: nearest integer to (n+3)^2 / 12
@pytest.mark.parametrize("total", list(range(0, 16)))
def test_coins_one_two_three_match_known_formula(total):
    expected = round((total + 3) ** 2 / 12)
    assert possible_change([1, 2, 3], total) == expected


@pytest.mark.parametrize(
    "total, expected",
    [
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 3),
        (4, 4),
        (5, 5),
        (6, 7),
        (10, 14),
    ],
)
def test_coins_one_two_three_exact_values(total, expected):
    assert possible_change([1, 2, 3], total) == expected


# Classic small cases
@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1, 2, 5], 5, 4),
        ([2, 3, 5], 10, 4),
        ([2], 3, 0),
        ([3], 9, 1),
        ([5, 10], 3, 0),
        ([5, 10], 15, 2),
        ([1, 5], 6, 2),
        ([1, 2, 3], 4, 4),
        ([3, 5], 8, 1),
        ([2, 5, 3, 6], 10, 5),
    ],
)
def test_small_known_values(coins, total, expected):
    assert possible_change(coins, total) == expected


# Classic US coin value
def test_us_coins_one_hundred_cents():
    assert possible_change([1, 5, 10, 25], 100) == 242


# Order of coin denominations must not change the count
@pytest.mark.parametrize(
    "coins",
    [
        [1, 5, 10, 25],
        [25, 10, 5, 1],
        [5, 1, 25, 10],
        [10, 25, 1, 5],
    ],
)
def test_coin_order_does_not_matter(coins):
    assert possible_change(coins, 11) == 4


@pytest.mark.parametrize("coins", [[2, 3, 5], [5, 3, 2], [3, 5, 2]])
def test_coin_order_does_not_matter_for_total_ten(coins):
    assert possible_change(coins, 10) == 4


# Tuples are accepted as the coins sequence
def test_tuple_coins_give_same_result_as_list():
    assert possible_change((1, 5, 10, 25), 11) == 4


# Input list must not be mutated
def test_does_not_mutate_coins_list():
    coins = [1, 5, 10, 25]
    snapshot = list(coins)
    possible_change(coins, 11)
    assert coins == snapshot


def test_does_not_mutate_coins_list_for_larger_total():
    coins = [2, 3, 5]
    snapshot = list(coins)
    possible_change(coins, 10)
    assert coins == snapshot


def test_does_not_mutate_coins_list_with_negative_total():
    coins = [1, 5]
    snapshot = list(coins)
    possible_change(coins, -3)
    assert coins == snapshot


# Repeated calls give consistent results (no hidden state)
def test_repeated_calls_are_consistent():
    first = possible_change([1, 5, 10, 25], 11)
    second = possible_change([1, 5, 10, 25], 11)
    assert first == second == 4


def test_calls_with_different_totals_do_not_interfere():
    assert possible_change([1, 5], 10) == 3
    assert possible_change([1, 5], 6) == 2
    assert possible_change([1, 5], 10) == 3


# Boundary: total exactly equal to a coin value
def test_exact_value_coins_1_5_total_5():
    assert possible_change([1, 5], 5) == 2


def test_exact_value_coins_1_5_10_total_10():
    assert possible_change([1, 5, 10], 10) == 4


def test_exact_value_coins_1_5_10_25_total_25():
    assert possible_change([1, 5, 10, 25], 25) == 13


# Monotonicity: adding a denomination never reduces the number of ways
def test_adding_a_coin_increases_count_exactly():
    assert possible_change([1, 5], 10) == 3
    assert possible_change([1, 5, 10], 10) == 4


@pytest.mark.parametrize("total", [0, 1, 5, 10, 15, 20])
def test_adding_coin_never_decreases_count(total):
    before = possible_change([1, 5], total)
    after = possible_change([1, 5, 10], total)
    assert after >= before


# Scaling: multiplying coins and total by k preserves the count
@pytest.mark.parametrize("k", [2, 3, 5])
@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 6])
def test_scaling_coins_and_total_preserves_count(k, n):
    base = possible_change([1, 2, 3], n)
    scaled = possible_change([k * 1, k * 2, k * 3], k * n)
    assert scaled == base


# Non-representable totals with all coins divisible by 5
@pytest.mark.parametrize("total", [1, 2, 3, 4, 6, 7, 8, 9, 11])
def test_all_multiples_of_five_cannot_make_non_multiples(total):
    assert possible_change([5, 10, 25], total) == 0

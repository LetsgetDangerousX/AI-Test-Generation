import pytest

from possible_change import possible_change


# --- Spec example ---------------------------------------------------------

def test_spec_example_eleven_cents_has_four_ways():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_known_hundred_cents_without_fifty_cent_coin():
    # Pennies, nickels, dimes, quarters: 242 ways to make 100 cents.
    assert possible_change([1, 5, 10, 25], 100) == 242


# --- Base cases: total == 0 --------------------------------------------------

@pytest.mark.parametrize(
    "coins",
    [
        [1, 5, 10, 25],
        [7],
        [2, 3],
        [1],
        [],
    ],
)
def test_zero_total_always_returns_one(coins):
    assert possible_change(coins, 0) == 1


# --- Base cases: no coins ----------------------------------------------------

@pytest.mark.parametrize("total", [1, 2, 5, 100])
def test_no_coins_positive_total_returns_zero(total):
    assert possible_change([], total) == 0


# --- Negative totals -------------------------------------------------------

@pytest.mark.parametrize(
    "coins, total",
    [
        ([1], -1),
        ([1, 5], -5),
        ([], -3),
        ([2], -100),
        ([1, 5, 10, 25], -11),
    ],
)
def test_negative_total_returns_zero(coins, total):
    assert possible_change(coins, total) == 0


# --- Single coin denomination -----------------------------------------------

@pytest.mark.parametrize(
    "coin, total, expected",
    [
        (1, 0, 1),
        (1, 1, 1),
        (1, 50, 1),
        (2, 4, 1),
        (2, 3, 0),
        (3, 9, 1),
        (3, 10, 0),
        (5, 25, 1),
        (5, 24, 0),
    ],
)
def test_single_coin_denomination(coin, total, expected):
    assert possible_change([coin], total) == expected


# --- Coin larger than total ------------------------------------------------

@pytest.mark.parametrize(
    "coins, total",
    [
        ([10, 25], 5),
        ([5], 4),
        ([3], 2),
        ([100], 99),
    ],
)
def test_all_coins_larger_than_total_returns_zero(coins, total):
    assert possible_change(coins, total) == 0


# --- Boundary: total equals a coin value -----------------------------------

@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([5], 5, 1),
        ([5, 10], 5, 1),
        ([5, 10], 10, 2),
        ([1], 1, 1),
    ],
)
def test_total_equal_to_coin_boundary(coins, total, expected):
    assert possible_change(coins, total) == expected


# --- Small hand-verified combinations --------------------------------------

@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([2, 3], 5, 1),    # 2+3
        ([2, 3], 7, 1),    # 2+2+3
        ([3, 5], 8, 1),    # 3+5
        ([1, 2, 5], 5, 4),  # 11111, 1112, 122, 5
        ([2, 3], 6, 2),    # 2+2+2, 3+3
    ],
)
def test_small_hand_verified_cases(coins, total, expected):
    assert possible_change(coins, total) == expected


# --- Two-coin formula: coins [1, 2] ----------------------------------------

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
        (7, 4),
        (8, 5),
        (9, 5),
        (10, 6),
    ],
)
def test_coins_one_and_two_follow_floor_formula(total, expected):
    assert possible_change([1, 2], total) == expected


# --- Coins {1, k}: count is floor(n / k) + 1 -------------------------------

@pytest.mark.parametrize("k", [2, 3, 5])
@pytest.mark.parametrize("total", [0, 1, 4, 7, 10, 15, 20])
def test_ones_plus_one_denomination_formula(k, total):
    assert possible_change([1, k], total) == total // k + 1


# --- Partitions into parts of size at most 3 -------------------------------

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
        (7, 8),
        (8, 10),
    ],
)
def test_coins_one_two_three_count_partitions_into_small_parts(total, expected):
    assert possible_change([1, 2, 3], total) == expected


# --- Order independence ----------------------------------------------------

@pytest.mark.parametrize(
    "coins",
    [
        [25, 10, 5, 1],
        [5, 1, 25, 10],
        [10, 25, 1, 5],
        [1, 25, 5, 10],
    ],
)
def test_coin_order_does_not_change_result(coins):
    expected = possible_change([1, 5, 10, 25], 30)
    assert possible_change(coins, 30) == expected


def test_reversed_coin_order_small_case():
    # Order-sensitive counting would yield 2 here; the answer is 2 ways
    # (1+1+1+1+1+1 and 5+1) regardless of order, so verify both orders.
    assert possible_change([5, 1], 6) == 2
    assert possible_change([1, 5], 6) == 2


# --- Monotonicity: adding a coin never reduces the count -------------------

@pytest.mark.parametrize("total", [0, 3, 6, 10, 15])
def test_adding_a_denomination_never_decreases_count(total):
    base = possible_change([1, 5], total)
    extended = possible_change([1, 5, 10], total)
    assert extended >= base


# --- Return type and input handling ----------------------------------------

def test_return_value_is_int():
    result = possible_change([1, 5, 10, 25], 11)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_input_coins_list_is_not_mutated():
    coins = [1, 5, 10, 25]
    snapshot = list(coins)
    possible_change(coins, 11)
    assert coins == snapshot


def test_repeated_calls_are_consistent():
    first = possible_change([1, 5, 10, 25], 50)
    second = possible_change([1, 5, 10, 25], 50)
    assert first == second


# --- Error conditions ------------------------------------------------------

def test_none_total_raises_type_error():
    with pytest.raises(TypeError):
        possible_change([1, 5], None)


def test_string_total_raises_type_error():
    with pytest.raises(TypeError):
        possible_change([1], "5")


# --- Recursion depth sanity ------------------------------------------------

def test_moderate_depth_single_coin_returns_one():
    assert possible_change([1], 200) == 1

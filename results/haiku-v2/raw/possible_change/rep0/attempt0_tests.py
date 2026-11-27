import pytest

from possible_change import possible_change


# --- Spec example ---------------------------------------------------------

def test_spec_example_returns_four():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_spec_example_result_is_int():
    assert type(possible_change([1, 5, 10, 25], 11)) is int


# --- Base case: total == 0 ------------------------------------------------

@pytest.mark.parametrize("coins", [
    [],
    [1],
    [1, 5, 10, 25],
    [7, 3],
])
def test_zero_total_has_exactly_one_way(coins):
    assert possible_change(coins, 0) == 1


def test_zero_total_with_empty_coins_is_one():
    assert possible_change([], 0) == 1


# --- Negative totals ------------------------------------------------------

@pytest.mark.parametrize("total", [-1, -5, -100])
def test_negative_total_returns_zero(total):
    assert possible_change([1, 5, 10, 25], total) == 0


@pytest.mark.parametrize("total", [-1, -2])
def test_negative_total_with_empty_coins_returns_zero(total):
    assert possible_change([], total) == 0


def test_negative_total_is_not_confused_with_zero():
    assert possible_change([1], -1) == 0
    assert possible_change([1], 0) == 1


# --- Empty coin list with positive total ----------------------------------

@pytest.mark.parametrize("total", [1, 2, 10, 100])
def test_empty_coins_positive_total_returns_zero(total):
    assert possible_change([], total) == 0


# --- Single coin denomination ---------------------------------------------

@pytest.mark.parametrize("total", [0, 1, 2, 3, 4, 5, 10, 50])
def test_single_coin_of_one_always_one_way(total):
    assert possible_change([1], total) == 1


@pytest.mark.parametrize(
    "total, expected",
    [
        (0, 1),
        (1, 0),
        (2, 1),
        (3, 0),
        (4, 1),
        (5, 0),
        (6, 1),
        (7, 0),
    ],
)
def test_single_coin_of_two(total, expected):
    assert possible_change([2], total) == expected


def test_single_coin_equal_to_total():
    assert possible_change([5], 5) == 1


def test_single_coin_larger_than_total():
    assert possible_change([5], 3) == 0


def test_single_coin_larger_than_total_by_one():
    assert possible_change([25], 24) == 0


# --- Coins larger than total are ignored ----------------------------------

def test_all_coins_larger_than_total_returns_zero():
    assert possible_change([5, 10], 3) == 0


def test_some_coins_larger_than_total_are_ignored():
    # Only the 1 and 2 coins can contribute to 2: {1,1} and {2}.
    assert possible_change([1, 2, 10, 25], 2) == 2


# --- Two-coin systems: floor(n/2) + 1 for coins [1, 2] --------------------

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
        (10, 6),
        (11, 6),
        (20, 11),
        (21, 11),
    ],
)
def test_coins_one_and_two(total, expected):
    assert possible_change([1, 2], total) == expected


def test_coins_one_and_two_at_100():
    assert possible_change([1, 2], 100) == 51


# --- Known small cases -----------------------------------------------------

@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1, 2, 5], 5, 4),     # 5 | 2+2+1 | 2+1+1+1 | 1+1+1+1+1
        ([1, 2, 3], 4, 4),     # 3+1 | 2+2 | 2+1+1 | 1+1+1+1
        ([2, 3], 1, 0),
        ([2, 3], 5, 1),        # 2+3
        ([2, 3], 6, 2),        # 3+3 | 2+2+2
        ([2, 4, 6], 7, 0),     # odd total cannot be formed from evens
        ([2, 4, 6], 8, 4),     # 6+2 | 4+4 | 4+2+2 | 2+2+2+2
        ([3, 5], 7, 0),
        ([3, 5], 8, 1),        # 3+5
    ],
)
def test_small_known_cases(coins, total, expected):
    assert possible_change(coins, total) == expected


# --- US coins ([1, 5, 10, 25]) --------------------------------------------

@pytest.mark.parametrize(
    "total, expected",
    [
        (0, 1),
        (1, 1),
        (4, 1),
        (5, 2),
        (10, 4),
        (11, 4),
        (25, 13),
    ],
)
def test_us_coins(total, expected):
    assert possible_change([1, 5, 10, 25], total) == expected


# --- Order independence ---------------------------------------------------

@pytest.mark.parametrize(
    "coins",
    [
        [1, 5, 10, 25],
        [25, 10, 5, 1],
        [10, 1, 25, 5],
        [5, 25, 1, 10],
    ],
)
def test_coin_order_does_not_change_result(coins):
    assert possible_change(coins, 11) == 4


# --- Input handling --------------------------------------------------------

def test_input_list_is_not_mutated():
    coins = [1, 5, 10, 25]
    possible_change(coins, 11)
    assert coins == [1, 5, 10, 25]


def test_repeated_calls_give_same_result():
    coins = [1, 5, 10, 25]
    first = possible_change(coins, 11)
    second = possible_change(coins, 11)
    assert first == second == 4


def test_tuple_of_coins_is_accepted():
    assert possible_change((1, 5, 10, 25), 11) == 4


# --- Boundary: total just above and below coin values ---------------------

@pytest.mark.parametrize(
    "total, expected",
    [
        (4, 0),   # just below the coin 5
        (5, 1),   # equal to the coin 5
        (6, 0),   # just above the coin 5, 1 cannot be combined with 5 here
    ],
)
def test_boundary_around_single_coin_value(total, expected):
    assert possible_change([5], total) == expected


# --- Moderate size, still fast --------------------------------------------

def test_moderate_total_with_two_coins():
    assert possible_change([1, 2], 200) == 101


def test_moderate_total_with_us_coins():
    # Verified by hand: number of ways to make 50 cents without half dollars.
    assert possible_change([1, 5, 10, 25], 50) == 49

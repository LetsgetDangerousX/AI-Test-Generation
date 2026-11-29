import pytest

from gcd import gcd


def _naive_gcd(a, b):
    """Reference implementation by exhaustive divisor search (gcd(0, 0) == 0)."""
    if a == 0 and b == 0:
        return 0
    best = 0
    for d in range(1, max(a, b) + 1):
        if a % d == 0 and b % d == 0:
            best = d
    return best


def _fib(n):
    """Iterative Fibonacci with F(0)=0, F(1)=1."""
    x, y = 0, 1
    for _ in range(n):
        x, y = y, x + y
    return x


# --- Spec example -----------------------------------------------------------

def test_spec_example_35_21():
    assert gcd(35, 21) == 7


# --- Known values --------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (12, 18, 6),
        (18, 12, 6),
        (17, 13, 1),
        (1, 1, 1),
        (1, 999, 1),
        (999, 1, 1),
        (100, 75, 25),
        (48, 180, 12),
        (270, 192, 6),
        (2**20, 2**10, 2**10),
        (7, 7, 7),
        (21, 35, 7),
        (35, 21, 7),
    ],
)
def test_known_values(a, b, expected):
    assert gcd(a, b) == expected


# --- Zero boundary ------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (0, 5, 5),
        (5, 0, 5),
        (0, 1, 1),
        (1, 0, 1),
        (0, 1000000, 1000000),
        (1000000, 0, 1000000),
        (0, 0, 0),
    ],
)
def test_zero_boundary(a, b, expected):
    assert gcd(a, b) == expected


def test_gcd_of_zero_and_zero_is_zero():
    assert gcd(0, 0) == 0


# --- Divisibility relationships -------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (4, 8, 4),
        (8, 4, 4),
        (9, 27, 9),
        (27, 9, 9),
        (1, 2, 1),
        (2, 1, 1),
    ],
)
def test_one_divides_other(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("a", [1, 2, 3, 10, 97, 1024])
def test_identical_arguments_return_argument(a):
    assert gcd(a, a) == a


# --- Boundary near small values -----------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (2, 3, 1),
        (3, 2, 1),
        (2, 4, 2),
        (4, 2, 2),
        (6, 4, 2),
        (4, 6, 2),
        (9, 6, 3),
        (6, 9, 3),
    ],
)
def test_small_boundary_pairs(a, b, expected):
    assert gcd(a, b) == expected


# --- Commutativity ---------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [(0, 9), (14, 21), (100, 35), (81, 153), (1, 500), (2**31 - 1, 2**20)],
)
def test_commutative(a, b):
    assert gcd(a, b) == gcd(b, a)


# --- Exhaustive comparison against reference on a small grid -----------------

def test_matches_reference_on_grid():
    for a in range(0, 41):
        for b in range(0, 41):
            assert gcd(a, b) == _naive_gcd(a, b), f"mismatch for ({a}, {b})"


# --- Algebraic properties -------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [(12, 18), (35, 21), (100, 75), (0, 9), (9, 0), (240, 46), (1071, 462)],
)
def test_result_divides_both_operands(a, b):
    g = gcd(a, b)
    assert g > 0
    assert a % g == 0
    assert b % g == 0


@pytest.mark.parametrize("k", [1, 2, 3, 7, 10])
@pytest.mark.parametrize("a, b", [(12, 18), (35, 21), (48, 180), (17, 5)])
def test_scaling_property(a, b, k):
    assert gcd(k * a, k * b) == k * gcd(a, b)


@pytest.mark.parametrize("a, b", [(12, 18), (35, 21), (100, 75), (17, 5)])
def test_gcd_with_multiple_is_same(a, b):
    # gcd(a, b) == gcd(a, b + a)
    assert gcd(a, b + a) == gcd(a, b)


def test_result_is_int_type():
    result = gcd(35, 21)
    assert isinstance(result, int)
    assert not isinstance(result, bool)
    assert result == 7


# --- Larger values ----------------------------------------------------------------

def test_large_common_power_of_ten():
    # 10**18 = 2**18 * 5**18 and 10**12 * 7 = 2**12 * 5**12 * 7
    assert gcd(10**18, 10**12 * 7) == 10**12


def test_large_coprime_mersenne_primes():
    # 2**61 - 1 and 2**31 - 1 are both prime and distinct.
    assert gcd(2**61 - 1, 2**31 - 1) == 1


def test_large_shared_factor():
    p = 1_000_003
    q = 999_983
    r = 1_000_033
    assert gcd(p * q * r, p * q) == p * q
    assert gcd(p * q * r, r) == r


# --- Fibonacci: deepest recursion among cases, with known result ---------------

def test_consecutive_fibonacci_are_coprime():
    # Consecutive Fibonacci numbers are coprime; this exercises many recursion steps.
    assert gcd(_fib(40), _fib(41)) == 1
    assert gcd(_fib(60), _fib(61)) == 1


@pytest.mark.parametrize(
    "m, n",
    [(40, 50), (36, 48), (30, 45), (24, 60)],
)
def test_fibonacci_gcd_identity(m, n):
    # Identity: gcd(F(m), F(n)) == F(gcd(m, n))
    from math import gcd as math_gcd

    assert gcd(_fib(m), _fib(n)) == _fib(math_gcd(m, n))

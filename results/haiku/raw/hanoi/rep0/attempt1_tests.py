import pytest

from hanoi import hanoi


PAIRS = [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]


def simulate(height, start, end, moves):
    """Replay moves on a fresh puzzle and return the final peg state.

    Disks are numbered 1 (smallest) to height (largest). Each peg is a list
    with the bottom disk first and the top disk last.
    """
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    for a, b in moves:
        assert pegs[a], f"move {(a, b)} takes from an empty peg"
        disk = pegs[a][-1]
        if pegs[b]:
            assert disk < pegs[b][-1], (
                f"move {(a, b)} places disk {disk} on smaller disk {pegs[b][-1]}"
            )
        pegs[a].pop()
        pegs[b].append(disk)
    return pegs


def disks_moved(height, start, moves):
    """Return the disk number moved by each step, replaying without checks."""
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    out = []
    for a, b in moves:
        disk = pegs[a].pop()
        pegs[b].append(disk)
        out.append(disk)
    return out


# ---------- exact expected values ----------

def test_height_zero_returns_empty_list():
    assert hanoi(0) == []


def test_height_zero_with_explicit_pegs_returns_empty_list():
    assert hanoi(0, 2, 3) == []


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_zero_returns_empty_list_for_all_peg_pairs(start, end):
    assert hanoi(0, start, end) == []


def test_height_one_single_move():
    assert hanoi(1, 1, 3) == [(1, 3)]


def test_height_two_default_pegs():
    assert hanoi(2, 1, 3) == [(1, 2), (1, 3), (2, 3)]


def test_height_three_default_pegs_exact():
    assert hanoi(3, 1, 3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_height_four_default_pegs_exact():
    assert hanoi(4, 1, 3) == [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2),
        (1, 3),
        (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]


def test_height_one_start_1_end_2():
    assert hanoi(1, 1, 2) == [(1, 2)]


def test_height_one_start_3_end_1():
    assert hanoi(1, 3, 1) == [(3, 1)]


def test_height_two_start_2_end_1():
    assert hanoi(2, 2, 1) == [(2, 3), (2, 1), (3, 1)]


# ---------- defaults and return type ----------

def test_default_arguments_match_explicit_1_to_3():
    for h in range(0, 6):
        assert hanoi(h) == hanoi(h, 1, 3)


def test_default_end_only_keeps_start_1():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_returns_list():
    assert isinstance(hanoi(3), list)


def test_each_step_is_a_pair_of_pegs():
    for step in hanoi(4, 2, 3):
        assert isinstance(step, tuple)
        assert len(step) == 2
        assert step[0] in (1, 2, 3)
        assert step[1] in (1, 2, 3)


def test_each_step_elements_are_plain_ints():
    for step in hanoi(4, 3, 2):
        assert type(step[0]) is int
        assert type(step[1]) is int


def test_each_step_moves_between_different_pegs():
    for a, b in hanoi(5, 1, 2):
        assert a != b


def test_independent_calls_do_not_share_state():
    first = hanoi(3, 1, 3)
    first.append((9, 9))
    first.clear()
    assert hanoi(3, 1, 3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


# ---------- minimality: exactly 2**n - 1 moves ----------

@pytest.mark.parametrize("height", range(0, 11))
def test_move_count_is_two_to_the_height_minus_one(height):
    assert len(hanoi(height, 1, 3)) == 2 ** height - 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", [1, 2, 3, 4, 7])
def test_move_count_minimal_for_all_peg_pairs(height, start, end):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


# ---------- validity: simulate every solution ----------

@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", range(0, 8))
def test_solution_is_legal_and_reaches_goal(height, start, end):
    moves = hanoi(height, start, end)
    pegs = simulate(height, start, end, moves)
    expected = list(range(height, 0, -1))
    assert pegs[end] == expected
    for peg in (1, 2, 3):
        if peg != end:
            assert pegs[peg] == [], f"peg {peg} should be empty"


def test_large_height_solution_is_legal():
    height = 10
    moves = hanoi(height, 1, 3)
    pegs = simulate(height, 1, 3, moves)
    assert pegs[3] == list(range(height, 0, -1))
    assert pegs[1] == [] and pegs[2] == []


# ---------- structural properties ----------

@pytest.mark.parametrize("height", range(1, 8))
def test_largest_disk_moves_exactly_once(height):
    start, end = 1, 3
    moves = hanoi(height, start, end)
    pegs = {1: list(range(height, 0, -1)), 2: [], 3: []}
    largest_moves = []
    for idx, (a, b) in enumerate(moves):
        if pegs[a][-1] == height:
            largest_moves.append((idx, a, b))
        pegs[b].append(pegs[a].pop())
    assert len(largest_moves) == 1
    _, a, b = largest_moves[0]
    assert (a, b) == (start, end)


@pytest.mark.parametrize("height", range(1, 8))
def test_smallest_disk_moves_on_every_other_step(height):
    moves = hanoi(height, 1, 3)
    disks = disks_moved(height, 1, moves)
    assert all(d == 1 for d in disks[::2])
    assert all(d != 1 for d in disks[1::2])


@pytest.mark.parametrize("height", range(1, 8))
def test_first_move_moves_smallest_disk_off_start_when_height_even_or_odd(height):
    moves = hanoi(height, 1, 3)
    first = moves[0]
    if height % 2 == 1:
        assert first == (1, 3)
    else:
        assert first == (1, 2)


@pytest.mark.parametrize("height", range(1, 8))
def test_recursive_decomposition_holds(height):
    start, end = 1, 3
    helper = 2
    expected = (
        hanoi(height - 1, start, helper)
        + [(start, end)]
        + hanoi(height - 1, helper, end)
    )
    assert hanoi(height, start, end) == expected


@pytest.mark.parametrize("height", range(1, 8))
def test_reversing_path_swaps_start_and_end_symmetry(height):
    forward = hanoi(height, 1, 3)
    backward = hanoi(height, 3, 1)
    assert len(forward) == len(backward)
    # Mirror mapping 1<->3 applied to forward solution is a valid solution from 3 to 1.
    mirror = {1: 3, 2: 2, 3: 1}
    mirrored = [(mirror[a], mirror[b]) for a, b in forward]
    pegs = simulate(height, 3, 1, mirrored)
    assert pegs[1] == list(range(height, 0, -1))


# ---------- boundary and error-free edge cases ----------

@pytest.mark.parametrize("start,end", PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_two_has_three_moves_ending_with_disk_on_target(start, end):
    moves = hanoi(2, start, end)
    assert len(moves) == 3
    assert moves[-1][1] == end
    assert simulate(2, start, end, moves)[end] == [2, 1]

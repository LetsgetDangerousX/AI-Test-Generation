import collections

import pytest

from hanoi import hanoi


PEGS = (1, 2, 3)
PEG_PAIRS = [(s, e) for s in PEGS for e in PEGS if s != e]


def simulate(height, start, end, moves):
    """Replay moves on a model of the puzzle and check every rule.

    Returns the list of disk ids in the order they were moved.
    """
    pegs = {1: [], 2: [], 3: []}
    # Bottom-to-top: largest disk first, smallest on top (end of list).
    pegs[start] = list(range(height, 0, -1))
    moved_disks = []

    for step in moves:
        assert isinstance(step, tuple) and len(step) == 2, f"bad step {step!r}"
        a, b = step
        assert a in pegs and b in pegs, f"invalid peg in step {step!r}"
        assert a != b, f"step moves onto the same peg: {step!r}"
        assert pegs[a], f"step {step!r} moves from an empty peg"
        disk = pegs[a][-1]
        if pegs[b]:
            assert pegs[b][-1] > disk, (
                f"step {step!r} places disk {disk} on smaller disk {pegs[b][-1]}"
            )
        pegs[a].pop()
        pegs[b].append(disk)
        moved_disks.append(disk)

    # Goal: whole stack on `end`, in original order, nothing elsewhere.
    assert pegs[end] == list(range(height, 0, -1))
    for peg in PEGS:
        if peg != end:
            assert pegs[peg] == []
    return moved_disks


# ---------------------------------------------------------------------------
# Height zero
# ---------------------------------------------------------------------------

def test_height_zero_default_pegs_returns_empty_list():
    assert hanoi(0) == []


@pytest.mark.parametrize("start,end", PEG_PAIRS)
def test_height_zero_any_pegs_returns_empty_list(start, end):
    assert hanoi(0, start, end) == []


# ---------------------------------------------------------------------------
# Height one
# ---------------------------------------------------------------------------

def test_height_one_default_is_single_move_1_to_3():
    assert hanoi(1) == [(1, 3)]


@pytest.mark.parametrize("start,end", PEG_PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


# ---------------------------------------------------------------------------
# Exact sequences for small heights
# ---------------------------------------------------------------------------

def test_height_two_default_exact_sequence():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_height_two_1_to_2_exact_sequence():
    assert hanoi(2, 1, 2) == [(1, 3), (1, 2), (3, 2)]


def test_height_two_3_to_1_exact_sequence():
    assert hanoi(2, 3, 1) == [(3, 2), (3, 1), (2, 1)]


def test_height_three_default_exact_sequence():
    assert hanoi(3) == [
        (1, 3), (1, 2), (3, 2), (1, 3),
        (2, 1), (2, 3), (1, 3),
    ]


# ---------------------------------------------------------------------------
# Shortest-solution length: 2**n - 1
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(0, 13))
def test_default_move_count_is_optimal(height):
    assert len(hanoi(height)) == 2 ** height - 1


@pytest.mark.parametrize("start,end", PEG_PAIRS)
@pytest.mark.parametrize("height", [1, 2, 5, 8])
def test_move_count_is_optimal_for_all_peg_pairs(height, start, end):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


# ---------------------------------------------------------------------------
# Legality and goal state via simulation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start,end", PEG_PAIRS)
@pytest.mark.parametrize("height", range(0, 8))
def test_moves_are_legal_and_solve_puzzle(height, start, end):
    simulate(height, start, end, hanoi(height, start, end))


@pytest.mark.parametrize("height", range(1, 9))
def test_default_moves_are_legal_and_solve_puzzle(height):
    simulate(height, 1, 3, hanoi(height))


# ---------------------------------------------------------------------------
# Per-disk move counts: disk k (1 = smallest) must move 2**(n-k) times
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start,end", PEG_PAIRS)
@pytest.mark.parametrize("height", range(1, 8))
def test_each_disk_moves_expected_number_of_times(height, start, end):
    disks = simulate(height, start, end, hanoi(height, start, end))
    counts = collections.Counter(disks)
    for k in range(1, height + 1):
        assert counts[k] == 2 ** (height - k), f"disk {k} moved {counts[k]} times"


# ---------------------------------------------------------------------------
# Endpoints of the solution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start,end", PEG_PAIRS)
@pytest.mark.parametrize("height", range(1, 8))
def test_first_move_leaves_start_and_last_move_enters_end(height, start, end):
    moves = hanoi(height, start, end)
    assert moves[0][0] == start
    assert moves[-1][1] == end


# ---------------------------------------------------------------------------
# Symmetry: relabelling pegs of the default solution gives the solution
# for any other peg pair.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("start,end", PEG_PAIRS)
@pytest.mark.parametrize("height", range(0, 7))
def test_result_is_peg_relabelling_of_default_solution(height, start, end):
    helper = ({1, 2, 3} - {start, end}).pop()
    mapping = {1: start, 2: helper, 3: end}
    expected = [(mapping[a], mapping[b]) for a, b in hanoi(height)]
    assert hanoi(height, start, end) == expected


# ---------------------------------------------------------------------------
# Defaults and output shape
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("height", range(0, 8))
def test_default_arguments_match_explicit_1_and_3(height):
    assert hanoi(height) == hanoi(height, 1, 3)


@pytest.mark.parametrize("height", range(0, 6))
def test_returns_list_of_int_pairs(height):
    result = hanoi(height)
    assert isinstance(result, list)
    for step in result:
        assert isinstance(step, tuple)
        assert len(step) == 2
        assert all(isinstance(peg, int) for peg in step)
        assert all(peg in PEGS for peg in step)
        assert step[0] != step[1]


def test_repeated_calls_are_deterministic():
    assert hanoi(6, 2, 1) == hanoi(6, 2, 1)


def test_returned_list_is_not_shared_between_calls():
    first = hanoi(3)
    first.append((9, 9))
    first.clear()
    assert hanoi(3) == [
        (1, 3), (1, 2), (3, 2), (1, 3),
        (2, 1), (2, 3), (1, 3),
    ]


@pytest.mark.parametrize("height", [1, 2, 3, 4, 10, 12])
def test_no_step_is_outside_pegs_one_to_three(height):
    for a, b in hanoi(height):
        assert a in PEGS and b in PEGS

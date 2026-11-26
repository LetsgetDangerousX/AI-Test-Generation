import itertools

import pytest

from hanoi import hanoi


PEGS = (1, 2, 3)
PAIRS = [(s, e) for s in PEGS for e in PEGS if s != e]
PERMUTATIONS = list(itertools.permutations(PEGS))


def reference_hanoi(height, start, end):
    """Independent reference: classic recursion with helper = 6 - start - end."""
    if height == 0:
        return []
    helper = 6 - start - end
    return (
        reference_hanoi(height - 1, start, helper)
        + [(start, end)]
        + reference_hanoi(height - 1, helper, end)
    )


def simulate(moves, height, start, end):
    """Replay moves on three pegs, enforcing the puzzle rules.

    Returns the final peg state. Each peg is a list ordered bottom to top.
    """
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))  # largest at bottom, smallest on top
    for step_no, (a, b) in enumerate(moves):
        assert a in pegs and b in pegs, f"step {step_no}: invalid peg in {(a, b)}"
        assert a != b, f"step {step_no}: source equals destination"
        assert pegs[a], f"step {step_no}: moving from empty peg {a}"
        disk = pegs[a].pop()
        if pegs[b]:
            assert pegs[b][-1] > disk, (
                f"step {step_no}: disk {disk} placed on smaller disk {pegs[b][-1]}"
            )
        pegs[b].append(disk)
    return pegs


# ---------- height 0 and height 1 ----------

def test_height_zero_default_pegs_returns_empty_list():
    assert hanoi(0) == []


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_zero_any_pegs_returns_empty_list(start, end):
    assert hanoi(0, start, end) == []


@pytest.mark.parametrize("start,end", PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


def test_height_one_default_args_is_1_to_3():
    assert hanoi(1) == [(1, 3)]


# ---------- exact expected sequences ----------

def test_height_two_exact_sequence_1_to_3():
    assert hanoi(2, 1, 3) == [(1, 2), (1, 3), (2, 3)]


def test_height_three_exact_sequence_1_to_3():
    assert hanoi(3, 1, 3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_height_two_exact_sequence_3_to_1():
    assert hanoi(2, 3, 1) == [(3, 2), (3, 1), (2, 1)]


def test_height_two_exact_sequence_2_to_1():
    assert hanoi(2, 2, 1) == [(2, 3), (2, 1), (3, 1)]


# ---------- defaults ----------

@pytest.mark.parametrize("height", range(0, 7))
def test_default_arguments_match_explicit_1_to_3(height):
    assert hanoi(height) == hanoi(height, 1, 3)


def test_default_start_only_uses_end_3():
    assert hanoi(3, 1) == hanoi(3, 1, 3)


# ---------- move count (shortest solution) ----------

@pytest.mark.parametrize("height", range(0, 13))
def test_move_count_is_two_to_n_minus_one(height):
    assert len(hanoi(height, 1, 3)) == 2 ** height - 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", [1, 2, 3, 4, 5, 6])
def test_move_count_independent_of_pegs(height, start, end):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


# ---------- agreement with reference ----------

@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", range(0, 9))
def test_matches_reference_recursion(height, start, end):
    assert hanoi(height, start, end) == reference_hanoi(height, start, end)


# ---------- rule validity via simulation ----------

@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", range(0, 8))
def test_moves_obey_rules_and_solve_puzzle(height, start, end):
    moves = hanoi(height, start, end)
    pegs = simulate(moves, height, start, end)
    assert pegs[end] == list(range(height, 0, -1))
    assert pegs[start] == []
    helper = 6 - start - end
    assert pegs[helper] == []


@pytest.mark.parametrize("height", range(1, 8))
def test_largest_disk_moves_exactly_once_in_the_middle(height):
    moves = hanoi(height, 1, 3)
    middle = 2 ** (height - 1) - 1
    assert moves[middle] == (1, 3)


# ---------- output format ----------

@pytest.mark.parametrize("height", [0, 1, 2, 3, 5])
def test_returns_list_of_two_tuples_of_valid_pegs(height):
    moves = hanoi(height, 2, 1)
    assert isinstance(moves, list)
    for move in moves:
        assert isinstance(move, tuple)
        assert len(move) == 2
        assert move[0] in PEGS
        assert move[1] in PEGS


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("height", range(1, 7))
def test_no_move_has_same_source_and_destination(height, start, end):
    for a, b in hanoi(height, start, end):
        assert a != b


def test_returns_fresh_list_each_call():
    first = hanoi(4, 1, 3)
    first.append((9, 9))
    first.clear()
    second = hanoi(4, 1, 3)
    assert second == reference_hanoi(4, 1, 3)


def test_repeated_calls_are_deterministic():
    assert hanoi(6, 3, 2) == hanoi(6, 3, 2)


# ---------- symmetry under peg relabeling ----------

@pytest.mark.parametrize("perm", PERMUTATIONS)
@pytest.mark.parametrize("height", range(0, 6))
def test_relabeling_pegs_relabels_solution(height, perm):
    mapping = {1: perm[0], 2: perm[1], 3: perm[2]}
    for start, end in PAIRS:
        original = hanoi(height, start, end)
        relabeled = [(mapping[a], mapping[b]) for a, b in original]
        assert relabeled == hanoi(height, mapping[start], mapping[end])

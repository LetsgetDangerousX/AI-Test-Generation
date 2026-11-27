import itertools
from collections import deque

import pytest

from hanoi import hanoi


PEGS = (1, 2, 3)
PAIRS = [(s, e) for s in PEGS for e in PEGS if s != e]


def _replay_and_check(height, start, end, steps):
    """Replay moves on a simulated 3-peg board and assert the puzzle is legally solved."""
    pegs = {1: [], 2: [], 3: []}
    # Bottom (largest) first, top (smallest) last.
    pegs[start] = list(range(height, 0, -1))
    for a, b in steps:
        assert a in pegs and b in pegs, f"invalid peg in step {(a, b)}"
        assert a != b, f"step moves disk to the same peg: {(a, b)}"
        assert pegs[a], f"step {(a, b)} moves from an empty peg"
        disk = pegs[a].pop()
        if pegs[b]:
            assert pegs[b][-1] > disk, f"step {(a, b)} places disk {disk} on smaller disk"
        pegs[b].append(disk)
    expected = list(range(height, 0, -1))
    for peg in PEGS:
        if peg == end:
            assert pegs[peg] == expected, "final stack is not complete/ordered on end peg"
        else:
            assert pegs[peg] == [], f"peg {peg} should be empty at the end"


def _shortest_distance(n, start, end):
    """Brute-force BFS over disk-position states to find the true minimum move count."""
    init = (start,) * n
    goal = (end,) * n
    dist = {init: 0}
    queue = deque([init])
    while queue:
        state = queue.popleft()
        if state == goal:
            return dist[state]
        for d in range(n):
            # Disk d may move only if no smaller disk sits on its peg.
            if any(state[j] == state[d] for j in range(d)):
                continue
            for b in PEGS:
                if b == state[d]:
                    continue
                # Cannot place disk d on a smaller disk.
                if any(state[j] == b for j in range(d)):
                    continue
                new = list(state)
                new[d] = b
                new = tuple(new)
                if new not in dist:
                    dist[new] = dist[state] + 1
                    queue.append(new)
    return None


# ---------- Height 0 ----------

@pytest.mark.parametrize("start, end", PAIRS)
def test_height_zero_returns_empty_list(start, end):
    assert hanoi(0, start, end) == []


def test_height_zero_default_args_returns_empty_list():
    assert hanoi(0) == []


# ---------- Height 1 ----------

@pytest.mark.parametrize("start, end", PAIRS)
def test_height_one_is_single_direct_move(start, end):
    assert hanoi(1, start, end) == [(start, end)]


def test_height_one_default_args():
    assert hanoi(1) == [(1, 3)]


# ---------- Exact sequences for small heights ----------

@pytest.mark.parametrize(
    "start, end, expected",
    [
        (1, 3, [(1, 3), (1, 2), (3, 2)][:0] + [(1, 2), (1, 3), (2, 3)]),
        (1, 2, [(1, 3), (1, 2), (3, 2)]),
        (2, 3, [(2, 1), (2, 3), (1, 3)]),
        (3, 1, [(3, 2), (3, 1), (2, 1)]),
    ],
)
def test_height_two_exact_sequences(start, end, expected):
    assert hanoi(2, start, end) == expected


def test_height_three_exact_sequence_one_to_three():
    expected = [
        (1, 3), (1, 2), (3, 2), (1, 3),
        (2, 1), (2, 3), (1, 3),
    ]
    assert hanoi(3, 1, 3) == expected


def test_default_arguments_match_explicit_one_to_three():
    for h in range(0, 7):
        assert hanoi(h) == hanoi(h, 1, 3)
        assert hanoi(h, 1) == hanoi(h, 1, 3)


# ---------- Move count is exactly 2^h - 1 ----------

@pytest.mark.parametrize("height", range(0, 11))
@pytest.mark.parametrize("start, end", PAIRS)
def test_move_count_is_two_to_the_height_minus_one(height, start, end):
    assert len(hanoi(height, start, end)) == 2 ** height - 1


# ---------- Legality and completion for all pairs ----------

@pytest.mark.parametrize("height", range(0, 9))
@pytest.mark.parametrize("start, end", PAIRS)
def test_moves_are_legal_and_solve_puzzle(height, start, end):
    steps = hanoi(height, start, end)
    _replay_and_check(height, start, end, steps)


@pytest.mark.parametrize("start, end", PAIRS)
def test_first_move_takes_top_disk_from_start(start, end):
    steps = hanoi(4, start, end)
    assert steps[0][0] == start


@pytest.mark.parametrize("start, end", PAIRS)
def test_last_move_places_disk_on_end(start, end):
    steps = hanoi(4, start, end)
    assert steps[-1][1] == end


# ---------- Optimality (true shortest length via BFS) ----------

@pytest.mark.parametrize("height", range(0, 6))
@pytest.mark.parametrize("start, end", PAIRS)
def test_length_matches_brute_force_shortest_path(height, start, end):
    steps = hanoi(height, start, end)
    assert len(steps) == _shortest_distance(height, start, end)


# ---------- Output format ----------

@pytest.mark.parametrize("height", [0, 1, 2, 5])
def test_returns_list_of_two_tuples_of_valid_pegs(height):
    steps = hanoi(height, 1, 3)
    assert isinstance(steps, list)
    for step in steps:
        assert isinstance(step, tuple)
        assert len(step) == 2
        a, b = step
        assert a in PEGS and b in PEGS
        assert a != b


def test_each_call_returns_fresh_list():
    first = hanoi(3, 1, 3)
    second = hanoi(3, 1, 3)
    assert first == second
    assert first is not second
    first.append((9, 9))
    assert hanoi(3, 1, 3) == second
    assert (9, 9) not in hanoi(3, 1, 3)


# ---------- Structural properties ----------

@pytest.mark.parametrize("height", range(1, 8))
def test_disk_moved_most_often_is_smallest(height):
    # Smallest disk moves on every other step in an optimal solution;
    # exactly ceil(moves/2) of the moves are made by the smallest disk.
    steps = hanoi(height, 1, 3)
    pegs = {1: list(range(height, 0, -1)), 2: [], 3: []}
    counts = {d: 0 for d in range(1, height + 1)}
    for a, b in steps:
        disk = pegs[a].pop()
        counts[disk] += 1
        pegs[b].append(disk)
    if height >= 1:
        assert counts[1] == 2 ** (height - 1)
        assert all(counts[1] >= counts[d] for d in counts)


@pytest.mark.parametrize("height", range(1, 8))
def test_largest_disk_moves_exactly_once(height):
    steps = hanoi(height, 1, 3)
    pegs = {1: list(range(height, 0, -1)), 2: [], 3: []}
    largest_moves = 0
    for a, b in steps:
        disk = pegs[a].pop()
        if disk == height:
            largest_moves += 1
        pegs[b].append(disk)
    assert largest_moves == 1


def test_recursion_is_consistent_with_decomposition():
    # Optimal solution for h from s to e must equal:
    # solve(h-1, s, helper) + [(s, e)] + solve(h-1, helper, e)
    for h in range(1, 8):
        for s, e in PAIRS:
            helper = ({1, 2, 3} - {s, e}).pop()
            expected = (
                hanoi(h - 1, s, helper)
                + [(s, e)]
                + hanoi(h - 1, helper, e)
            )
            assert hanoi(h, s, e) == expected


# ---------- Performance / boundary ----------

def test_larger_height_runs_quickly_and_correctly():
    steps = hanoi(12, 1, 3)
    assert len(steps) == 2 ** 12 - 1
    _replay_and_check(12, 1, 3, steps)

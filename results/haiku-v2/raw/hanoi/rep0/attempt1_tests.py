from collections import deque

import pytest

from hanoi import hanoi

PEGS = (1, 2, 3)
PAIRS = [(s, e) for s in PEGS for e in PEGS if s != e]


def reference_hanoi(n, s, e):
    """Independent reference: the helper peg is the one not in {s, e}, since pegs sum to 6."""
    if n == 0:
        return []
    h = 6 - s - e
    return reference_hanoi(n - 1, s, h) + [(s, e)] + reference_hanoi(n - 1, h, e)


def apply_moves(height, start, moves):
    """Replay moves on a fresh stack, asserting every rule of the puzzle. Returns final pegs."""
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))  # bottom (largest) ... top (smallest) is last
    for a, b in moves:
        assert a != b, f"move {(a, b)} does not change peg"
        assert pegs[a], f"move {(a, b)} from empty peg {a}"
        disk = pegs[a].pop()
        assert not pegs[b] or pegs[b][-1] > disk, (
            f"disk {disk} placed on smaller disk {pegs[b][-1] if pegs[b] else None}"
        )
        pegs[b].append(disk)
    return pegs


def replay_disks(height, start, moves):
    """Replay moves with rule checks and return the disk id moved at each step."""
    pegs = {1: [], 2: [], 3: []}
    pegs[start] = list(range(height, 0, -1))
    moved = []
    for a, b in moves:
        assert a != b, f"move {(a, b)} does not change peg"
        assert pegs[a], f"move {(a, b)} from empty peg {a}"
        disk = pegs[a].pop()
        assert not pegs[b] or pegs[b][-1] > disk, (
            f"disk {disk} placed on smaller disk {pegs[b][-1] if pegs[b] else None}"
        )
        pegs[b].append(disk)
        moved.append(disk)
    return moved


def bfs_shortest(n, start, end):
    """Breadth-first search over all configurations; returns the true minimum move count."""
    def peg_index(p):
        return p - 1

    init = [(), (), ()]
    init[peg_index(start)] = tuple(range(n, 0, -1))
    goal = [(), (), ()]
    goal[peg_index(end)] = tuple(range(n, 0, -1))
    init, goal = tuple(init), tuple(goal)

    dist = {init: 0}
    queue = deque([init])
    while queue:
        state = queue.popleft()
        if state == goal:
            return dist[state]
        for a in range(3):
            if not state[a]:
                continue
            disk = state[a][-1]
            for b in range(3):
                if a == b:
                    continue
                if state[b] and state[b][-1] < disk:
                    continue
                new = list(state)
                new[a] = state[a][:-1]
                new[b] = state[b] + (disk,)
                new_state = tuple(new)
                if new_state not in dist:
                    dist[new_state] = dist[state] + 1
                    queue.append(new_state)
    return None


# --- Base cases ---

def test_height_zero_returns_empty_list():
    assert hanoi(0) == []


def test_height_zero_with_explicit_pegs_returns_empty_list():
    assert hanoi(0, 2, 3) == []


def test_single_disk_default_pegs():
    assert hanoi(1) == [(1, 3)]


@pytest.mark.parametrize(
    "start,end,expected",
    [
        (1, 2, [(1, 2)]),
        (1, 3, [(1, 3)]),
        (2, 1, [(2, 1)]),
        (2, 3, [(2, 3)]),
        (3, 1, [(3, 1)]),
        (3, 2, [(3, 2)]),
    ],
)
def test_single_disk_all_peg_pairs(start, end, expected):
    assert hanoi(1, start, end) == expected


def test_two_disks_exact_sequence():
    assert hanoi(2) == [(1, 2), (1, 3), (2, 3)]


def test_three_disks_exact_sequence():
    assert hanoi(3) == [
        (1, 3), (1, 2), (3, 2), (1, 3), (2, 1), (2, 3), (1, 3),
    ]


def test_four_disks_exact_sequence():
    assert hanoi(4) == [
        (1, 2), (1, 3), (2, 3), (1, 2), (3, 1), (3, 2), (1, 2),
        (1, 3), (2, 3), (2, 1), (3, 1), (2, 3), (1, 2), (1, 3), (2, 3),
    ]


def test_default_arguments_match_explicit_1_to_3():
    for n in range(0, 8):
        assert hanoi(n) == hanoi(n, 1, 3)


# --- Output structure ---

@pytest.mark.parametrize("n", range(0, 8))
def test_output_is_list_of_two_tuples_of_pegs(n):
    steps = hanoi(n)
    assert isinstance(steps, list)
    for step in steps:
        assert isinstance(step, tuple)
        assert len(step) == 2
        a, b = step
        assert a in PEGS and b in PEGS
        assert a != b


@pytest.mark.parametrize("n", range(0, 8))
def test_each_call_returns_fresh_list(n):
    first = hanoi(n)
    first.append((9, 9))
    second = hanoi(n)
    assert (9, 9) not in second
    assert second == reference_hanoi(n, 1, 3)


# --- Move count (optimality) ---

@pytest.mark.parametrize("n", range(0, 13))
def test_move_count_is_two_to_the_n_minus_one(n):
    assert len(hanoi(n)) == 2 ** n - 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(0, 9))
def test_move_count_optimal_for_all_peg_pairs(start, end, n):
    assert len(hanoi(n, start, end)) == 2 ** n - 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(1, 5))
def test_length_equals_true_bfs_minimum(start, end, n):
    assert len(hanoi(n, start, end)) == bfs_shortest(n, start, end)


# --- Validity by simulation ---

@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(1, 9))
def test_moves_are_legal_and_solve_puzzle(start, end, n):
    moves = hanoi(n, start, end)
    pegs = apply_moves(n, start, moves)
    assert pegs[end] == list(range(n, 0, -1))
    for p in PEGS:
        if p != end:
            assert pegs[p] == []


@pytest.mark.parametrize("n", range(1, 7))
def test_first_move_takes_top_disk_from_start(n):
    steps = hanoi(n, 1, 3)
    assert steps[0][0] == 1


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(1, 7))
def test_last_move_lands_on_end_peg(start, end, n):
    assert hanoi(n, start, end)[-1][1] == end


@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(0, 8))
def test_matches_independent_reference(start, end, n):
    assert hanoi(n, start, end) == reference_hanoi(n, start, end)


# --- Structural properties ---

@pytest.mark.parametrize("start,end", PAIRS)
@pytest.mark.parametrize("n", range(2, 8))
def test_recursive_decomposition(start, end, n):
    helper = 6 - start - end
    steps = hanoi(n, start, end)
    half = 2 ** (n - 1) - 1
    assert steps[:half] == hanoi(n - 1, start, helper)
    assert steps[half] == (start, end)
    assert steps[half + 1:] == hanoi(n - 1, helper, end)


@pytest.mark.parametrize("n", range(1, 8))
def test_largest_disk_moves_exactly_once(n):
    steps = hanoi(n, 1, 3)
    disks = replay_disks(n, 1, steps)
    middle = 2 ** (n - 1) - 1
    assert disks.count(n) == 1
    assert disks.index(n) == middle
    assert steps[middle] == (1, 3)


@pytest.mark.parametrize("n", range(1, 8))
def test_disk_k_moves_two_to_the_n_minus_k_times(n):
    steps = hanoi(n, 1, 3)
    disks = replay_disks(n, 1, steps)
    for k in range(1, n + 1):
        assert disks.count(k) == 2 ** (n - k)


@pytest.mark.parametrize("n", range(1, 8))
def test_reversed_swapped_forward_solution_is_backward_solution(n):
    forward = hanoi(n, 1, 3)
    backward = hanoi(n, 3, 1)
    assert backward == [(b, a) for a, b in reversed(forward)]
    assert len(forward) == len(backward)


def test_moves_are_deterministic_across_calls():
    assert hanoi(10) == hanoi(10)


# --- Boundary and performance ---

def test_large_height_completes_quickly_and_is_correct_length():
    steps = hanoi(16, 1, 3)
    assert len(steps) == 2 ** 16 - 1
    assert steps[0] == reference_hanoi(16, 1, 3)[0]
    assert steps[-1] == (2, 3) or steps[-1] == (1, 3)


def test_large_height_moves_are_legal():
    n = 12
    steps = hanoi(n, 2, 1)
    pegs = apply_moves(n, 2, steps)
    assert pegs[1] == list(range(n, 0, -1))

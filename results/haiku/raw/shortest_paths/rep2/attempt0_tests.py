import copy
import math
import random

import pytest

from shortest_paths import shortest_paths


SPEC_EDGES = {
    ('A', 'B'): 3,
    ('A', 'C'): 3,
    ('A', 'F'): 5,
    ('C', 'B'): -2,
    ('C', 'D'): 7,
    ('C', 'E'): 4,
    ('D', 'E'): -5,
    ('E', 'F'): -1,
}
SPEC_EXPECTED = {'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4}


# ---------- Normal cases ----------

def test_spec_example():
    assert shortest_paths('A', SPEC_EDGES) == SPEC_EXPECTED


def test_spec_example_returns_exact_node_set():
    result = shortest_paths('A', SPEC_EDGES)
    assert set(result) == {'A', 'B', 'C', 'D', 'E', 'F'}


def test_returns_dict():
    assert isinstance(shortest_paths('A', SPEC_EDGES), dict)


@pytest.mark.parametrize(
    "edges, expected",
    [
        # shorter path uses a negative edge found later
        ({('A', 'B'): 4, ('A', 'C'): 2, ('C', 'B'): -3},
         {'A': 0, 'B': -1, 'C': 2}),
        # negative edge after a direct, more expensive edge
        ({('A', 'B'): 1, ('B', 'C'): -2, ('A', 'C'): 5},
         {'A': 0, 'B': 1, 'C': -1}),
        # diamond with exact float arithmetic
        ({('A', 'B'): 1.5, ('A', 'C'): 2.25, ('B', 'D'): 0.5, ('C', 'D'): -1.0},
         {'A': 0, 'B': 1.5, 'C': 2.25, 'D': 1.25}),
        # a longer chain beats a direct expensive edge
        ({('A', 'B'): 2, ('B', 'C'): 2, ('A', 'C'): 10, ('C', 'D'): -1, ('B', 'D'): 5},
         {'A': 0, 'B': 2, 'C': 4, 'D': 3}),
        # positive self-loop does not change anything
        ({('A', 'A'): 5, ('A', 'B'): 2},
         {'A': 0, 'B': 2}),
        # zero-weight cycle (not negative) is allowed
        ({('A', 'B'): 1, ('B', 'A'): -1},
         {'A': 0, 'B': 1}),
        # integer node ids
        ({(1, 2): 3, (2, 3): -1, (1, 3): 5},
         {1: 0, 2: 3, 3: 2}),
    ],
)
def test_small_graphs(edges, expected):
    source = next(iter(expected)) if not isinstance(next(iter(expected)), int) else 1
    if 'A' in expected:
        source = 'A'
    assert shortest_paths(source, edges) == expected


# ---------- Edge and boundary cases ----------

def test_no_edges_returns_only_source_at_zero():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_positive_edge():
    assert shortest_paths('A', {('A', 'B'): 7}) == {'A': 0, 'B': 7}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -7}) == {'A': 0, 'B': -7}


def test_single_zero_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_source_distance_is_zero_even_when_source_is_a_target():
    result = shortest_paths('A', {('B', 'A'): 4, ('A', 'B'): 1})
    assert result['A'] == 0
    assert result['B'] == 1


def test_unreachable_cycle_gets_infinity():
    edges = {('A', 'B'): 1, ('C', 'D'): 2, ('D', 'C'): 3}
    result = shortest_paths('A', edges)
    assert result == {'A': 0, 'B': 1, 'C': math.inf, 'D': math.inf}
    assert math.isinf(result['C'])
    assert math.isinf(result['D'])


def test_unreachable_self_loop_gets_infinity():
    result = shortest_paths('A', {('A', 'B'): 2, ('C', 'C'): 1})
    assert result['A'] == 0
    assert result['B'] == 2
    assert math.isinf(result['C'])


@pytest.mark.parametrize("n", [2, 3, 10, 50])
def test_reverse_ordered_chain_needs_full_number_of_passes(n):
    # Edges inserted so each relaxation pass only advances one hop.
    edges = {(i, i + 1): 1 for i in reversed(range(n - 1))}
    assert shortest_paths(0, edges) == {i: i for i in range(n)}


@pytest.mark.parametrize("n", [2, 3, 10, 50])
def test_reverse_ordered_negative_chain(n):
    edges = {(i, i + 1): -1 for i in reversed(range(n - 1))}
    assert shortest_paths(0, edges) == {i: -i for i in range(n)}


def test_forward_ordered_chain():
    n = 20
    edges = {(i, i + 1): 2 for i in range(n - 1)}
    assert shortest_paths(0, edges) == {i: 2 * i for i in range(n)}


# ---------- Order and input handling ----------

def test_edge_insertion_order_does_not_change_result():
    items = list(SPEC_EDGES.items())
    rng = random.Random(12345)
    for _ in range(20):
        rng.shuffle(items)
        assert shortest_paths('A', dict(items)) == SPEC_EXPECTED


def test_input_graph_is_not_mutated():
    edges = copy.deepcopy(SPEC_EDGES)
    shortest_paths('A', edges)
    assert edges == SPEC_EDGES


def test_repeated_calls_are_independent():
    first = shortest_paths('A', SPEC_EDGES)
    second = shortest_paths('A', SPEC_EDGES)
    assert first == second == SPEC_EXPECTED


# ---------- Error conditions ----------

@pytest.mark.parametrize("bad_weight", ["x", None])
def test_non_numeric_weight_raises_type_error(bad_weight):
    with pytest.raises(TypeError):
        shortest_paths('A', {('A', 'B'): bad_weight})


# ---------- Randomized cross-check against an independent DAG oracle ----------

def _random_dag(n, rng):
    edges = {}
    for i in range(n - 1):
        edges[(i, i + 1)] = rng.randint(-5, 5)
    for i in range(n):
        for j in range(i + 2, n):
            if rng.random() < 0.2:
                edges[(i, j)] = rng.randint(-5, 5)
    return edges


def _dag_reference(n, edges):
    # Nodes are 0..n-1 and every edge goes forward, so index order is topological.
    dist = {0: 0}
    for j in range(1, n):
        dist[j] = min(dist[i] + w for (i, t), w in edges.items() if t == j)
    return dist


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_random_dag_matches_reference(seed):
    n = 30
    rng = random.Random(seed)
    edges = _random_dag(n, rng)
    assert shortest_paths(0, edges) == _dag_reference(n, edges)

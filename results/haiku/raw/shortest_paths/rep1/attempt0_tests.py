import heapq
import random

import pytest

from shortest_paths import shortest_paths

INF = float('inf')

# The specification does not define behavior for invalid input, so these tests
# only cover valid inputs (no negative-weight cycles, and every node that
# appears as a source of an edge also appears as a destination or is the source).


def _chain_reversed(n, weight):
    """Chain v0 -> v1 -> ... -> v(n-1), listed in reverse order so that each
    relaxation pass advances the frontier by exactly one hop. This forces
    Bellman-Ford to use all V-1 passes to settle the last node."""
    nodes = [f"v{i}" for i in range(n)]
    edges = {}
    for i in reversed(range(n - 1)):
        edges[(nodes[i], nodes[i + 1])] = weight
    return nodes, edges


def _dijkstra(source, base):
    """Reference for non-negative weights, used to validate random graphs."""
    adj = {}
    nodes = set()
    for (u, v), w in base.items():
        adj.setdefault(u, []).append((v, w))
        nodes.update((u, v))
    dist = {node: None for node in nodes}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d != dist[u]:
            continue
        for v, w in adj.get(u, []):
            nd = d + w
            if dist[v] is None or nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


# --- Specification example ---------------------------------------------------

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


def test_spec_example_exact_result():
    assert shortest_paths('A', SPEC_EDGES) == {
        'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4,
    }


def test_spec_example_keys_are_exactly_the_graph_nodes():
    result = shortest_paths('A', SPEC_EDGES)
    assert set(result) == {'A', 'B', 'C', 'D', 'E', 'F'}


def test_spec_example_independent_of_edge_insertion_order():
    reversed_edges = dict(reversed(list(SPEC_EDGES.items())))
    assert shortest_paths('A', reversed_edges) == {
        'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4,
    }


# --- Small, focused cases ------------------------------------------------------

@pytest.mark.parametrize(
    "source, edges, expected",
    [
        # empty graph: only the source exists
        ('A', {}, {'A': 0}),
        # self-loop with positive weight does not change the source
        ('A', {('A', 'A'): 5}, {'A': 0}),
        # single positive edge
        ('A', {('A', 'B'): 7}, {'A': 0, 'B': 7}),
        # single negative edge
        ('A', {('A', 'B'): -7}, {'A': 0, 'B': -7}),
        # zero-weight edge
        ('A', {('A', 'B'): 0}, {'A': 0, 'B': 0}),
        # two-node cycle with positive total weight; source stays 0
        ('A', {('A', 'B'): 1, ('B', 'A'): 1}, {'A': 0, 'B': 1}),
        # negative edge beats a direct heavier route
        ('A', {('A', 'B'): 4, ('A', 'C'): 2, ('C', 'B'): -5},
         {'A': 0, 'B': -3, 'C': 2}),
        # diamond with two equal-length routes
        ('A', {('A', 'B'): 1, ('A', 'C'): 1, ('B', 'D'): 1, ('C', 'D'): 1},
         {'A': 0, 'B': 1, 'C': 1, 'D': 2}),
        # zero-weight cycle is allowed (it is not negative)
        ('A', {('A', 'B'): 0, ('B', 'A'): 0, ('B', 'C'): 5},
         {'A': 0, 'B': 0, 'C': 5}),
        # negative path through an intermediate node beats a zero direct edge
        ('A', {('A', 'B'): -1, ('B', 'C'): -1, ('A', 'C'): 0},
         {'A': 0, 'B': -1, 'C': -2}),
        # non-integer weights that are exactly representable in binary
        ('A', {('A', 'B'): 0.5, ('B', 'C'): 0.25}, {'A': 0, 'B': 0.5, 'C': 0.75}),
        # large integers
        ('A', {('A', 'B'): 10**12, ('B', 'C'): 10**12},
         {'A': 0, 'B': 10**12, 'C': 2 * 10**12}),
    ],
)
def test_small_graphs(source, edges, expected):
    assert shortest_paths(source, edges) == expected


def test_source_is_zero_even_when_it_is_only_a_destination_of_positive_cycle():
    edges = {('A', 'B'): 2, ('B', 'C'): 2, ('C', 'A'): 2}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 2, 'C': 4}


def test_source_not_reached_from_start_node_keeps_zero():
    # Cycle through the source with positive total weight.
    edges = {('A', 'B'): 1, ('B', 'C'): 1, ('C', 'A'): 1}
    result = shortest_paths('A', edges)
    assert result['A'] == 0
    assert result == {'A': 0, 'B': 1, 'C': 2}


# --- Unreachable nodes ---------------------------------------------------------

def test_unreachable_nodes_are_infinite():
    # X and Y form a cycle that the source cannot reach.
    edges = {('A', 'B'): 1, ('X', 'Y'): 2, ('Y', 'X'): 3}
    result = shortest_paths('A', edges)
    assert result == {'A': 0, 'B': 1, 'X': INF, 'Y': INF}
    assert result['X'] == INF
    assert result['Y'] == INF


def test_node_with_only_incoming_edge_from_unreachable_cycle_is_infinite():
    # B is reachable; the unreachable cycle X<->Y feeds an edge into B.
    edges = {('A', 'C'): 1, ('X', 'Y'): 1, ('Y', 'X'): 1, ('Y', 'B'): -10}
    result = shortest_paths('A', edges)
    assert result['C'] == 1
    assert result['X'] == INF
    assert result['Y'] == INF
    assert result['B'] == INF


# --- Boundary: number of relaxation passes -------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 7, 12])
def test_reversed_chain_requires_v_minus_one_passes(n):
    nodes, edges = _chain_reversed(n, weight=1)
    result = shortest_paths('v0', edges)
    assert result == {nodes[i]: i for i in range(n)}


@pytest.mark.parametrize("n", [3, 6, 9])
def test_reversed_negative_chain_requires_v_minus_one_passes(n):
    nodes, edges = _chain_reversed(n, weight=-2)
    result = shortest_paths('v0', edges)
    assert result == {nodes[i]: -2 * i for i in range(n)}


# --- Input handling ------------------------------------------------------------

def test_input_dict_is_not_mutated():
    edges = dict(SPEC_EDGES)
    snapshot = dict(edges)
    shortest_paths('A', edges)
    assert edges == snapshot


def test_returns_a_dict():
    assert isinstance(shortest_paths('A', SPEC_EDGES), dict)


def test_integer_weights_produce_integer_results():
    result = shortest_paths('A', {('A', 'B'): 3, ('B', 'C'): -1})
    assert type(result['A']) is int
    assert type(result['B']) is int
    assert type(result['C']) is int


def test_repeated_calls_are_independent():
    first = shortest_paths('A', SPEC_EDGES)
    second = shortest_paths('A', SPEC_EDGES)
    assert first == second
    assert first is not second


# --- Randomized cross-check against a reference (fixed seeds) -----------------

@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_random_graphs_with_negative_edges_match_reference(seed):
    # Weights are built from non-negative base weights plus a potential
    # difference: w(u, v) = base(u, v) + h(u) - h(v). Every cycle has total
    # weight equal to its base total (>= 0), so there are no negative cycles.
    # A path s -> t has weight base_path + h(s) - h(t), so the exact expected
    # distances follow from a Dijkstra run on the base weights.
    rng = random.Random(seed)
    n = 8
    nodes = [f"n{i}" for i in range(n)]
    h = {v: rng.randint(-20, 20) for v in nodes}

    base = {}
    # A Hamiltonian cycle guarantees every node is reachable and has in/out edges.
    for i in range(n):
        base[(nodes[i], nodes[(i + 1) % n])] = rng.randint(0, 10)
    for _ in range(15):
        u, v = rng.sample(nodes, 2)
        base[(u, v)] = rng.randint(0, 10)

    weights = {(u, v): b + h[u] - h[v] for (u, v), b in base.items()}
    source = nodes[0]

    dist = _dijkstra(source, base)
    expected = {t: dist[t] + h[source] - h[t] for t in nodes}

    assert shortest_paths(source, weights) == expected

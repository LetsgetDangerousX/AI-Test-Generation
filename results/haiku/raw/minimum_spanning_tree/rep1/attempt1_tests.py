import heapq
import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


# ---------------------------------------------------------------------------
# Helpers (independent oracles used to verify the implementation's output)
# ---------------------------------------------------------------------------

def _vertices(weight_by_edge):
    return {v for edge in weight_by_edge for v in edge}


def _is_spanning_tree(weight_by_edge, edges):
    """True iff `edges` is a spanning tree over the vertices of the graph."""
    vertices = _vertices(weight_by_edge)
    if not vertices:
        return len(edges) == 0
    if len(edges) != len(vertices) - 1:
        return False
    parent = {v: v for v in vertices}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:  # cycle (or self-loop)
            return False
        parent[ru] = rv
    return True  # n-1 acyclic edges over n vertices => spanning tree


def _total_weight(weight_by_edge, edges):
    return sum(weight_by_edge[e] for e in edges)


def _brute_force_min_weight(weight_by_edge):
    """Exhaustively find the minimum total weight of any spanning tree."""
    vertices = _vertices(weight_by_edge)
    if len(vertices) <= 1:
        return 0
    edges = list(weight_by_edge)
    best = None
    for combo in itertools.combinations(edges, len(vertices) - 1):
        if _is_spanning_tree(weight_by_edge, combo):
            weight = _total_weight(weight_by_edge, combo)
            if best is None or weight < best:
                best = weight
    assert best is not None, "reference graph must be connected"
    return best


def _prim_min_weight(weight_by_edge):
    """Reference MST weight via Prim's algorithm (independent of Kruskal)."""
    vertices = _vertices(weight_by_edge)
    if not vertices:
        return 0
    adj = {v: [] for v in vertices}
    for (u, v), w in weight_by_edge.items():
        if u != v:
            adj[u].append((w, v))
            adj[v].append((w, u))
    start = min(vertices)
    seen = {start}
    heap = list(adj[start])
    heapq.heapify(heap)
    total = 0
    while heap and len(seen) < len(vertices):
        w, v = heapq.heappop(heap)
        if v in seen:
            continue
        seen.add(v)
        total += w
        for item in adj[v]:
            if item[1] not in seen:
                heapq.heappush(heap, item)
    assert len(seen) == len(vertices), "reference graph must be connected"
    return total


def _random_connected_graph(seed, n, extra_prob, max_weight):
    """Deterministic random connected undirected graph on n shuffled labels."""
    rng = random.Random(seed)
    labels = list(range(n))
    rng.shuffle(labels)
    graph = {}
    used = set()

    def add(a, b):
        pair = frozenset((a, b))
        if a == b or pair in used:
            return
        used.add(pair)
        edge = (a, b) if rng.random() < 0.5 else (b, a)
        graph[edge] = rng.randint(1, max_weight)

    for i in range(1, n):  # random spanning tree guarantees connectivity
        add(labels[i], labels[rng.randrange(i)])
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < extra_prob:
                add(labels[i], labels[j])
    return graph


# ---------------------------------------------------------------------------
# Normal cases
# ---------------------------------------------------------------------------

def test_spec_example_exact_result():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_triangle_drops_heaviest_edge():
    graph = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_path_graph_keeps_all_edges():
    graph = {(1, 2): 7, (2, 3): 1, (3, 4): 4}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (3, 4)}


def test_heavy_bridge_is_kept_when_only_option():
    graph = {(1, 2): 1, (2, 3): 1, (3, 4): 100}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (3, 4)}


def test_heavy_edge_avoided_when_cheaper_route_exists():
    graph = {(1, 2): 1, (2, 3): 1, (3, 4): 100, (4, 5): 1, (3, 5): 2}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (4, 5), (3, 5)}


def test_negative_weights_are_minimized_correctly():
    graph = {(1, 2): -5, (2, 3): -1, (1, 3): -10}
    assert minimum_spanning_tree(graph) == {(1, 3), (1, 2)}


def test_zero_weights():
    graph = {(1, 2): 0, (2, 3): 0, (1, 3): 0, (3, 4): 0}
    result = minimum_spanning_tree(graph)
    assert _is_spanning_tree(graph, result)
    assert _total_weight(graph, result) == 0


def test_float_weights():
    graph = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_very_large_integer_weights():
    big = 10 ** 18
    graph = {(1, 2): big, (2, 3): big + 1, (1, 3): big - 1}
    assert minimum_spanning_tree(graph) == {(1, 3), (1, 2)}


def test_string_vertices_exact_result():
    graph = {("a", "b"): 1, ("b", "c"): 2, ("a", "c"): 0}
    assert minimum_spanning_tree(graph) == {("a", "c"), ("a", "b")}


def test_mixed_type_vertices_exact_result():
    graph = {(1, "x"): 1, ("x", 2): 2, (1, 2): 3}
    assert minimum_spanning_tree(graph) == {(1, "x"), ("x", 2)}


def test_tuple_vertices_grid_unit_weights():
    nodes = [(0, 0), (0, 1), (1, 0), (1, 1)]
    graph = {
        ((0, 0), (0, 1)): 1,
        ((0, 0), (1, 0)): 1,
        ((0, 1), (1, 1)): 1,
        ((1, 0), (1, 1)): 1,
    }
    result = minimum_spanning_tree(graph)
    assert len(result) == len(nodes) - 1
    assert _is_spanning_tree(graph, result)
    assert _total_weight(graph, result) == 3


def test_returned_edges_preserve_input_orientation():
    graph = {(2, 1): 1, (3, 2): 2}
    assert minimum_spanning_tree(graph) == {(2, 1), (3, 2)}


def test_returned_type_is_set():
    result = minimum_spanning_tree({(1, 2): 1})
    assert isinstance(result, set)


# ---------------------------------------------------------------------------
# Edge and boundary cases
# ---------------------------------------------------------------------------

def test_empty_graph_returns_empty_set():
    result = minimum_spanning_tree({})
    assert result == set()
    assert isinstance(result, set)


def test_single_edge_is_returned():
    assert minimum_spanning_tree({(1, 2): 42}) == {(1, 2)}


def test_single_self_loop_yields_empty_tree():
    assert minimum_spanning_tree({(1, 1): 3}) == set()


def test_self_loop_is_never_selected_even_if_lightest():
    graph = {(1, 1): -100, (1, 2): 5}
    assert minimum_spanning_tree(graph) == {(1, 2)}


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 8])
def test_equal_weight_cycle_yields_spanning_tree(n):
    graph = {(i, (i + 1) % n): 5 for i in range(n)}
    result = minimum_spanning_tree(graph)
    assert len(result) == n - 1
    assert result <= set(graph)
    assert _is_spanning_tree(graph, result)


@pytest.mark.parametrize("n", [2, 3, 5, 10, 50])
def test_complete_graph_equal_weights_has_n_minus_one_edges(n):
    graph = {}
    for i in range(n):
        for j in range(i + 1, n):
            graph[(i, j)] = 1
    result = minimum_spanning_tree(graph)
    assert len(result) == n - 1
    assert _is_spanning_tree(graph, result)


def test_heavier_edge_skipped_inside_cycle_exact():
    graph = {(1, 2): 1, (2, 3): 1, (3, 4): 1, (4, 1): 9}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3), (3, 4)}


def test_extreme_negative_and_positive_mix():
    graph = {(1, 2): -2**40, (2, 3): 2**40, (1, 3): 0}
    assert minimum_spanning_tree(graph) == {(1, 2), (1, 3)}


def test_tie_weights_still_produce_minimum_total():
    graph = {(1, 2): 2, (2, 3): 2, (3, 4): 2, (4, 1): 2, (1, 3): 2}
    result = minimum_spanning_tree(graph)
    assert _is_spanning_tree(graph, result)
    assert _total_weight(graph, result) == 6


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_input_dict_is_not_mutated():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    snapshot = dict(graph)
    minimum_spanning_tree(graph)
    assert graph == snapshot


def test_each_call_returns_fresh_set():
    graph = {(1, 2): 1, (2, 3): 2}
    first = minimum_spanning_tree(graph)
    second = minimum_spanning_tree(graph)
    assert first == second
    assert first is not second
    first.add((9, 9))
    assert (9, 9) not in minimum_spanning_tree(graph)


@pytest.mark.parametrize("shuffle_seed", range(8))
def test_distinct_weights_result_independent_of_insertion_order(shuffle_seed):
    base = _random_connected_graph(seed=123, n=12, extra_prob=0.3, max_weight=10**6)
    rng = random.Random(shuffle_seed)
    distinct = rng.sample(range(1, 10**6), len(base))
    graph = {edge: w for edge, w in zip(base, distinct)}

    items = list(graph.items())
    rng.shuffle(items)
    permuted = dict(items)

    assert minimum_spanning_tree(permuted) == minimum_spanning_tree(graph)


# ---------------------------------------------------------------------------
# Correctness against independent oracles
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(60))
def test_matches_brute_force_on_small_random_graphs(seed):
    n = 2 + seed % 5  # 2..6 vertices
    graph = _random_connected_graph(seed, n=n, extra_prob=0.5, max_weight=5)
    result = minimum_spanning_tree(graph)
    assert isinstance(result, set)
    assert result <= set(graph)
    assert _is_spanning_tree(graph, result)
    assert _total_weight(graph, result) == _brute_force_min_weight(graph)


@pytest.mark.parametrize("seed", range(20))
def test_matches_prim_on_larger_random_graphs(seed):
    n = 10 + 2 * seed  # 10..48 vertices
    graph = _random_connected_graph(seed, n=n, extra_prob=0.15, max_weight=1000)
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert _is_spanning_tree(graph, result)
    assert _total_weight(graph, result) == _prim_min_weight(graph)


def test_path_with_random_weights_returns_every_edge():
    n = 1000
    rng = random.Random(7)
    graph = {(i, i + 1): rng.randint(-10**6, 10**6) for i in range(n - 1)}
    result = minimum_spanning_tree(graph)
    assert result == set(graph)
    assert len(result) == n - 1


def test_star_graph_returns_every_edge():
    graph = {(0, i): i for i in range(1, 200)}
    assert minimum_spanning_tree(graph) == set(graph)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_three_element_key_raises_value_error():
    with pytest.raises(ValueError):
        minimum_spanning_tree({(1, 2, 3): 1})


def test_scalar_key_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({5: 1})


def test_none_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        minimum_spanning_tree(None)


def test_incomparable_weights_raise_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): None, (2, 3): 1})

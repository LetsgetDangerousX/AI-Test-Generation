import heapq
import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


# ---------------------------------------------------------------------------
# Helpers (independent reference implementations used only to build oracles)
# ---------------------------------------------------------------------------

def _vertices(weight_by_edge):
    return {x for edge in weight_by_edge for x in edge}


def _is_spanning_tree(edges, vertices):
    """True if `edges` is acyclic and connects all `vertices` (requires >= 1 vertex)."""
    parent = {v: v for v in vertices}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = 0
    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        parent[ru] = rv
        count += 1
    return count == len(vertices) - 1


def _undirected(edges):
    return {frozenset(e) for e in edges}


def _prim_reference(weight_by_edge):
    """Simple O(V*E) Prim's algorithm; used as an oracle for unique-weight graphs."""
    vertices = _vertices(weight_by_edge)
    start = min(vertices)
    visited = {start}
    chosen = set()
    while len(visited) < len(vertices):
        best = None
        for (u, v), w in weight_by_edge.items():
            if (u in visited) != (v in visited):
                if best is None or w < best[0]:
                    best = (w, (u, v))
        chosen.add(best[1])
        visited.update(best[1])
    return chosen


def _connected_graph(seed, n, extra_max, weight_fn):
    """Random connected simple graph on vertices 0..n-1 with fixed seed."""
    rng = random.Random(seed)
    order = list(range(n))
    rng.shuffle(order)
    pairs = set()
    for i in range(1, n):
        j = rng.randrange(i)
        pairs.add(frozenset((order[i], order[j])))
    candidates = [frozenset(p) for p in itertools.combinations(range(n), 2)]
    candidates = [p for p in candidates if p not in pairs]
    rng.shuffle(candidates)
    take = rng.randint(0, min(extra_max, len(candidates)))
    pairs.update(candidates[:take])

    graph = {}
    for p in sorted(pairs, key=lambda s: tuple(sorted(s))):
        u, v = sorted(p)
        if rng.random() < 0.5:
            u, v = v, u
        graph[(u, v)] = weight_fn(rng)
    return graph


# ---------------------------------------------------------------------------
# Specification example and basic behaviour
# ---------------------------------------------------------------------------

def test_spec_example_exact_edges():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_returns_a_set_instance():
    result = minimum_spanning_tree({(1, 2): 1})
    assert isinstance(result, set)


def test_empty_graph_returns_empty_set():
    assert minimum_spanning_tree({}) == set()


def test_single_edge_graph_returns_that_edge():
    assert minimum_spanning_tree({(1, 2): 7}) == {(1, 2)}


def test_single_vertex_with_only_self_loop_returns_empty_set():
    assert minimum_spanning_tree({("a", "a"): 3}) == set()


def test_self_loop_with_zero_weight_is_never_chosen():
    graph = {(1, 2): 1, (2, 3): 2, (3, 3): 0, (1, 3): 3}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


@pytest.mark.parametrize(
    "graph, expected",
    [
        ({(1, 2): 5, (2, 1): 3}, {(2, 1)}),
        ({(2, 1): 3, (1, 2): 5}, {(2, 1)}),
        ({(1, 2): 3, (2, 1): 5}, {(1, 2)}),
    ],
)
def test_parallel_edges_keep_only_the_cheaper_one(graph, expected):
    assert minimum_spanning_tree(graph) == expected


def test_result_edges_are_original_keys_with_original_orientation():
    graph = {("b", "a"): 1, ("c", "b"): 2, ("a", "c"): 3}
    result = minimum_spanning_tree(graph)
    assert result == {("b", "a"), ("c", "b")}
    assert all(e in graph for e in result)


def test_input_dict_is_not_mutated():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    snapshot = dict(graph)
    keys_before = list(graph.keys())
    minimum_spanning_tree(graph)
    assert graph == snapshot
    assert list(graph.keys()) == keys_before


# ---------------------------------------------------------------------------
# Minimality: the heaviest edge of a cycle must be dropped
# ---------------------------------------------------------------------------

def test_triangle_drops_heaviest_edge():
    graph = {("a", "b"): 1, ("b", "c"): 2, ("a", "c"): 3}
    assert minimum_spanning_tree(graph) == {("a", "b"), ("b", "c")}


def test_cheapest_edges_listed_last_are_still_chosen():
    graph = {(1, 2): 9, (2, 3): 8, (3, 4): 1, (1, 4): 2, (1, 3): 3}
    result = minimum_spanning_tree(graph)
    assert result == {(3, 4), (1, 4), (2, 3)}
    assert sum(graph[e] for e in result) == 11


def test_transitive_cycle_is_rejected_via_merged_components():
    # (1,2) and (3,4) form two components; (2,3) merges them;
    # (1,4) would close a cycle through all four vertices and must be rejected.
    graph = {(1, 2): 1, (3, 4): 2, (2, 3): 3, (1, 4): 4}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (2, 3)}


@pytest.mark.parametrize("n", [3, 4, 5, 10, 50])
def test_cycle_closing_edge_is_heaviest_and_dropped(n):
    graph = {(i, i + 1): i + 1 for i in range(n - 1)}
    graph[(n - 1, 0)] = n + 10
    expected = {(i, i + 1) for i in range(n - 1)}
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("seed", range(5))
def test_cycle_with_shuffled_unique_weights_drops_exactly_the_max(seed):
    n = 12
    rng = random.Random(seed)
    weights = rng.sample(range(1, 1000), n)
    cycle = [(i, (i + 1) % n) for i in range(n)]
    graph = dict(zip(cycle, weights))
    max_edge = max(graph, key=graph.__getitem__)
    expected = set(cycle) - {max_edge}
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("k", [1, 2, 5, 10])
def test_star_with_heavy_leaf_chords_keeps_only_star(k):
    graph = {(0, i): i for i in range(1, k + 1)}
    for i in range(1, k + 1):
        for j in range(i + 1, k + 1):
            graph[(i, j)] = 100
    expected = {(0, i) for i in range(1, k + 1)}
    assert minimum_spanning_tree(graph) == expected


def test_path_with_heavy_chords_keeps_only_path():
    n = 8
    graph = {(i, i + 1): 1 for i in range(n - 1)}
    for i in range(n):
        for j in range(i + 2, n):
            graph[(i, j)] = 50
    expected = {(i, i + 1) for i in range(n - 1)}
    assert minimum_spanning_tree(graph) == expected


def test_all_equal_weights_yield_spanning_tree_with_v_minus_one_edges():
    graph = {(i, (i + 1) % 6): 1 for i in range(6)}
    result = minimum_spanning_tree(graph)
    assert len(result) == 5
    assert result <= set(graph)
    assert _is_spanning_tree(result, _vertices(graph))


# ---------------------------------------------------------------------------
# Weight types and boundary values
# ---------------------------------------------------------------------------

def test_negative_weights_are_minimized_correctly():
    graph = {("a", "b"): -5, ("b", "c"): -1, ("a", "c"): -3}
    result = minimum_spanning_tree(graph)
    assert result == {("a", "b"), ("a", "c")}
    assert sum(graph[e] for e in result) == -8


def test_float_weights():
    graph = {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_zero_weights_and_huge_integer_weights():
    graph = {(1, 2): 0, (2, 3): 0, (1, 3): 10 ** 18}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_mixed_negative_zero_and_positive_weights():
    graph = {(1, 2): -2, (2, 3): 0, (3, 4): 2, (1, 4): -1, (2, 4): 1}
    result = minimum_spanning_tree(graph)
    assert result == {(1, 2), (1, 4), (2, 3)}
    assert sum(graph[e] for e in result) == -3


# ---------------------------------------------------------------------------
# Vertex label types
# ---------------------------------------------------------------------------

def test_string_vertex_labels():
    graph = {("north", "south"): 1, ("south", "east"): 2, ("north", "east"): 3}
    assert minimum_spanning_tree(graph) == {("north", "south"), ("south", "east")}


def test_tuple_vertex_labels():
    graph = {
        ((0, 0), (0, 1)): 1,
        ((0, 1), (1, 1)): 1,
        ((0, 0), (1, 1)): 5,
    }
    result = minimum_spanning_tree(graph)
    assert result == {((0, 0), (0, 1)), ((0, 1), (1, 1))}


def test_mixed_type_vertex_labels_are_handled():
    graph = {(1, "one"): 4, ("one", (2,)): 1, (1, (2,)): 2}
    result = minimum_spanning_tree(graph)
    assert result == {("one", (2,)), (1, (2,))}


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [None, 42])
def test_non_mapping_input_raises(bad_input):
    with pytest.raises((AttributeError, TypeError)):
        minimum_spanning_tree(bad_input)


@pytest.mark.parametrize("bad_key", [(1, 2, 3), (1,), 5])
def test_malformed_edge_key_raises(bad_key):
    with pytest.raises((TypeError, ValueError)):
        minimum_spanning_tree({bad_key: 1})


# ---------------------------------------------------------------------------
# Randomized oracle tests (fixed seeds)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(40))
def test_small_graphs_with_ties_match_brute_force_minimum(seed):
    graph = _connected_graph(
        seed,
        n=2 + seed % 5,
        extra_max=4,
        weight_fn=lambda rng: rng.randint(1, 5),
    )
    vertices = _vertices(graph)
    keys = list(graph)
    best = min(
        sum(graph[e] for e in combo)
        for combo in itertools.combinations(keys, len(vertices) - 1)
        if _is_spanning_tree(combo, vertices)
    )

    result = minimum_spanning_tree(graph)

    assert isinstance(result, set)
    assert result <= set(graph)
    assert _is_spanning_tree(result, vertices)
    assert sum(graph[e] for e in result) == best


@pytest.mark.parametrize("seed", range(10))
def test_larger_graphs_with_unique_weights_match_prim(seed):
    rng = random.Random(1000 + seed)
    n = 30 + seed * 3
    graph = _connected_graph(
        1000 + seed,
        n=n,
        extra_max=3 * n,
        weight_fn=lambda _rng: 0,  # placeholder, replaced below
    )
    unique = rng.sample(range(1, 10 ** 6), len(graph))
    graph = {e: w for e, w in zip(graph, unique)}

    result = minimum_spanning_tree(graph)
    expected = _prim_reference(graph)

    assert _undirected(result) == _undirected(expected)
    assert _is_spanning_tree(result, _vertices(graph))

import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _vertices(weight_by_edge):
    return {v for edge in weight_by_edge for v in edge}


def _total(weight_by_edge, edges):
    return sum(weight_by_edge[e] for e in edges)


def _find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _is_spanning_tree(vertices, edges):
    if not vertices:
        return len(edges) == 0
    parent = {v: v for v in vertices}
    for u, v in edges:
        ru = _find(parent, u)
        rv = _find(parent, v)
        if ru == rv:
            return False  # cycle
        parent[ru] = rv
    roots = {_find(parent, v) for v in vertices}
    return len(roots) == 1


def _brute_force_min_weight(weight_by_edge):
    vertices = _vertices(weight_by_edge)
    k = len(vertices) - 1
    best = None
    for combo in itertools.combinations(list(weight_by_edge), k):
        if _is_spanning_tree(vertices, combo):
            w = _total(weight_by_edge, combo)
            if best is None or w < best:
                best = w
    return best


def _random_connected_graph(seed, n):
    rng = random.Random(seed)
    graph = {}
    for i in range(1, n):
        p = rng.randrange(i)
        key = (p, i) if rng.random() < 0.5 else (i, p)
        graph[key] = rng.randint(-5, 20)
    tree_pairs = {frozenset(e) for e in graph}
    candidates = [
        (a, b)
        for a in range(n)
        for b in range(a + 1, n)
        if frozenset((a, b)) not in tree_pairs
    ]
    rng.shuffle(candidates)
    for a, b in candidates[: rng.randint(0, 4)]:
        key = (a, b) if rng.random() < 0.5 else (b, a)
        graph[key] = rng.randint(-5, 20)
    return graph


# ---------------------------------------------------------------------------
# Spec example and explicit expected results
# ---------------------------------------------------------------------------

def test_spec_example_exact_result():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_spec_example_total_weight_is_30():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert _total(graph, minimum_spanning_tree(graph)) == 30


@pytest.mark.parametrize(
    "graph, expected",
    [
        pytest.param({("a", "b"): 5}, {("a", "b")}, id="single_edge"),
        pytest.param({}, set(), id="empty_graph"),
        pytest.param({(1, 2): 5, (2, 1): 3}, {(2, 1)}, id="parallel_reverse_keys_pick_cheaper"),
        pytest.param({(1, 1): 0, (1, 2): 5}, {(1, 2)}, id="self_loop_ignored"),
        pytest.param(
            {(7, 7): -100, (7, 8): 1, (8, 9): 2, (7, 9): 3},
            {(7, 8), (8, 9)},
            id="cheap_self_loop_ignored",
        ),
        pytest.param(
            {(1, 2): 1, (2, 3): 2, (1, 3): 3},
            {(1, 2), (2, 3)},
            id="triangle_drops_heaviest",
        ),
        pytest.param(
            {("b", "a"): 1, ("c", "b"): 2},
            {("b", "a"), ("c", "b")},
            id="orientation_preserved",
        ),
        pytest.param(
            {(1, 2): -5, (2, 3): -1, (1, 3): 0},
            {(1, 2), (2, 3)},
            id="negative_weights",
        ),
        pytest.param(
            {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 1.0},
            {(1, 2), (2, 3)},
            id="float_weights",
        ),
        pytest.param(
            {(1, 2): 10**18, (2, 3): 10**18 + 1, (1, 3): 10**18 + 2},
            {(1, 2), (2, 3)},
            id="huge_int_weights",
        ),
        pytest.param(
            {(1, "a"): 2, ("a", (2,)): 1, (1, (2,)): 3},
            {(1, "a"), ("a", (2,))},
            id="mixed_vertex_types",
        ),
        pytest.param(
            {(1, 2): 3, (2, 3): 1, (3, 4): 2},
            {(1, 2), (2, 3), (3, 4)},
            id="path_needs_all_edges",
        ),
        pytest.param(
            {(0, 1): 5, (1, 2): 1, (2, 3): 4, (3, 4): 2, (4, 0): 3},
            {(1, 2), (3, 4), (4, 0), (2, 3)},
            id="five_cycle_drops_heaviest",
        ),
        pytest.param(
            {(1, 2): 1, (1, 3): 2, (1, 4): 3, (2, 3): 4, (2, 4): 5, (3, 4): 6},
            {(1, 2), (1, 3), (1, 4)},
            id="k4_distinct_weights",
        ),
        pytest.param(
            {(0, 1): 4, (0, 2): 1, (0, 3): 3, (0, 4): 2},
            {(0, 1), (0, 2), (0, 3), (0, 4)},
            id="star_needs_all_edges",
        ),
        pytest.param(
            {(1, 2): 100, (1, 3): 1, (2, 3): 2},
            {(1, 3), (2, 3)},
            id="heavy_edge_listed_first",
        ),
    ],
)
def test_explicit_cases(graph, expected):
    assert minimum_spanning_tree(graph) == expected


# ---------------------------------------------------------------------------
# Ties and equal weights
# ---------------------------------------------------------------------------

def test_all_equal_weights_k4_gives_spanning_tree_of_three_edges():
    graph = {
        (1, 2): 7, (1, 3): 7, (1, 4): 7,
        (2, 3): 7, (2, 4): 7, (3, 4): 7,
    }
    result = minimum_spanning_tree(graph)
    assert len(result) == 3
    assert result <= set(graph)
    assert _is_spanning_tree(_vertices(graph), result)
    assert _total(graph, result) == 21


def test_all_zero_weights_triangle():
    graph = {(1, 2): 0, (2, 3): 0, (1, 3): 0}
    result = minimum_spanning_tree(graph)
    assert len(result) == 2
    assert _is_spanning_tree(_vertices(graph), result)
    assert _total(graph, result) == 0


# ---------------------------------------------------------------------------
# Order independence
# ---------------------------------------------------------------------------

_BASE_GRAPH = {(1, 2): 4, (2, 3): 1, (3, 4): 3, (4, 1): 2, (1, 3): 5}


@pytest.mark.parametrize("order", list(itertools.permutations(_BASE_GRAPH)))
def test_result_independent_of_insertion_order(order):
    graph = {e: _BASE_GRAPH[e] for e in order}
    assert minimum_spanning_tree(graph) == {(2, 3), (4, 1), (3, 4)}


# ---------------------------------------------------------------------------
# Structural properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(2, 8))
def test_complete_graph_distinct_weights_yields_n_minus_1_edges(n):
    graph = {}
    counter = 1
    for i in range(n):
        for j in range(i + 1, n):
            graph[(i, j)] = counter
            counter += 1
    result = minimum_spanning_tree(graph)
    assert len(result) == n - 1
    assert result <= set(graph)
    assert _is_spanning_tree(_vertices(graph), result)


@pytest.mark.parametrize(
    "graph",
    [
        pytest.param({(1, 2): 1, (2, 3): 1, (3, 4): 1, (4, 1): 1}, id="cycle_unit_weights"),
        pytest.param({(1, 2): 9, (2, 3): 8, (3, 1): 7}, id="triangle_descending_weights"),
    ],
)
def test_result_is_always_acyclic_and_spanning(graph):
    result = minimum_spanning_tree(graph)
    assert _is_spanning_tree(_vertices(graph), result)


def test_returns_set_not_list_or_dict():
    graph = {(1, 2): 1, (2, 3): 2}
    result = minimum_spanning_tree(graph)
    assert isinstance(result, set)
    assert not isinstance(result, (list, dict))


def test_result_edges_are_exact_input_keys():
    graph = {("x", "y"): 2, ("y", "z"): 1, ("z", "x"): 3}
    result = minimum_spanning_tree(graph)
    for edge in result:
        assert edge in graph
        assert graph[edge] in graph.values()
    assert result == {("y", "z"), ("x", "y")}


# ---------------------------------------------------------------------------
# State and mutation
# ---------------------------------------------------------------------------

def test_input_dict_not_mutated():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    snapshot = dict(graph)
    minimum_spanning_tree(graph)
    assert graph == snapshot


def test_repeated_calls_do_not_leak_state():
    first = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    second = {(4, 5): 1, (5, 6): 2, (4, 6): 3}
    assert minimum_spanning_tree(first) == {(1, 2), (2, 3)}
    assert minimum_spanning_tree(second) == {(4, 5), (5, 6)}
    assert minimum_spanning_tree(first) == {(1, 2), (2, 3)}


def test_returned_set_is_fresh_object():
    graph = {(1, 2): 1, (2, 3): 2}
    a = minimum_spanning_tree(graph)
    b = minimum_spanning_tree(graph)
    assert a == b
    assert a is not b
    a.add(("bogus", "edge"))
    assert ("bogus", "edge") not in minimum_spanning_tree(graph)


# ---------------------------------------------------------------------------
# Randomized comparison against brute force (fixed seeds)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(40))
def test_random_connected_graph_matches_brute_force(seed):
    n = 2 + seed % 5
    graph = _random_connected_graph(seed, n)
    result = minimum_spanning_tree(graph)
    assert isinstance(result, set)
    assert result <= set(graph)
    assert _is_spanning_tree(_vertices(graph), result)
    assert _total(graph, result) == _brute_force_min_weight(graph)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_three_element_key_raises_value_error():
    with pytest.raises(ValueError):
        minimum_spanning_tree({(1, 2, 3): 1})


def test_non_iterable_key_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({5: 1})


def test_incomparable_weights_raise_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): None, (2, 3): 1})

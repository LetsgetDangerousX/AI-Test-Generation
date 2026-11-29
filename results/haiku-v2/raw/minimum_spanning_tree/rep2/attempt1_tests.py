import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def _vertices(weight_by_edge):
    return {v for edge in weight_by_edge for v in edge}


def _is_spanning_tree(edges, vertices):
    """True if `edges` form a tree on exactly `vertices` (non-empty)."""
    if len(edges) != len(vertices) - 1:
        return False
    parent = {v: v for v in vertices}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        parent[ru] = rv
    return True


def _brute_force_mst(weight_by_edge):
    """Exhaustive minimum spanning tree; only valid for small graphs."""
    vertices = _vertices(weight_by_edge)
    best_total = None
    best_edges = None
    for combo in itertools.combinations(weight_by_edge, len(vertices) - 1):
        if _is_spanning_tree(combo, vertices):
            total = sum(weight_by_edge[e] for e in combo)
            if best_total is None or total < best_total:
                best_total = total
                best_edges = set(combo)
    return best_edges


def _random_connected_graph(seed):
    """Deterministic connected graph with distinct weights (unique MST)."""
    rng = random.Random(seed)
    n = 3 + seed % 4
    max_extra = n * (n - 1) // 2 - (n - 1)
    extra = min(seed % 5, max_extra)
    order = list(range(n))
    rng.shuffle(order)
    pairs = []
    for i in range(1, n):
        pairs.append((order[i], order[rng.randrange(i)]))
    count = len(pairs) + extra
    present = set(pairs)
    while len(pairs) < count:
        a, b = rng.sample(range(n), 2)
        if (a, b) in present or (b, a) in present:
            continue
        present.add((a, b))
        pairs.append((a, b))
    weights = rng.sample(range(1, 1000), count)
    return dict(zip(pairs, weights))


# ---------------------------------------------------------------------------
# Spec example and small hand-verified graphs
# ---------------------------------------------------------------------------

def test_spec_example():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


@pytest.mark.parametrize(
    "graph, expected",
    [
        pytest.param({(1, 2): 1}, {(1, 2)}, id="single-edge"),
        pytest.param(
            {(1, 2): 1, (2, 3): 2, (1, 3): 3},
            {(1, 2), (2, 3)},
            id="triangle-heaviest-dropped",
        ),
        pytest.param(
            {(0, 1): 5, (1, 2): 1, (2, 3): 2, (3, 0): 3},
            {(1, 2), (2, 3), (3, 0)},
            id="4-cycle-heaviest-first-key",
        ),
        pytest.param(
            {(0, 1): 1, (1, 2): 2, (2, 3): 3, (3, 0): 4},
            {(0, 1), (1, 2), (2, 3)},
            id="4-cycle-heaviest-last-key",
        ),
        pytest.param(
            {(1, 2): 1, (3, 4): 1, (1, 3): 2, (2, 4): 3, (4, 5): 4},
            {(1, 2), (3, 4), (1, 3), (4, 5)},
            id="cycle-check-across-merged-components",
        ),
        pytest.param(
            {(0, 1): 4, (0, 2): 3, (0, 3): 2, (0, 4): 1},
            {(0, 1), (0, 2), (0, 3), (0, 4)},
            id="star-all-edges-kept",
        ),
        pytest.param(
            {(1, 2): -5, (2, 3): -1, (1, 3): 0},
            {(1, 2), (2, 3)},
            id="negative-weights",
        ),
        pytest.param(
            {(1, 2): 0, (2, 3): 0, (1, 3): 1},
            {(1, 2), (2, 3)},
            id="zero-weights",
        ),
        pytest.param(
            {(1, 2): 0.5, (2, 3): 0.25, (1, 3): 0.75},
            {(2, 3), (1, 2)},
            id="float-weights",
        ),
        pytest.param(
            {("a", "b"): 1, ("b", "c"): 2, ("a", "c"): 3},
            {("a", "b"), ("b", "c")},
            id="string-labels",
        ),
        pytest.param(
            {((0, 0), (0, 1)): 2, ((0, 1), (1, 1)): 1, ((0, 0), (1, 1)): 5},
            {((0, 1), (1, 1)), ((0, 0), (0, 1))},
            id="tuple-labels",
        ),
        pytest.param(
            {(1, 2): 5, (2, 1): 3},
            {(2, 1)},
            id="parallel-edges-keep-lighter",
        ),
        pytest.param(
            {(1, 1): 0, (1, 2): 5},
            {(1, 2)},
            id="self-loop-ignored",
        ),
        pytest.param(
            {(1, 1): -10, (1, 2): 5, (2, 2): -3, (2, 3): 7, (1, 3): 9},
            {(1, 2), (2, 3)},
            id="multiple-self-loops-ignored",
        ),
        pytest.param(
            {(2, 1): 1, (3, 2): 2, (1, 3): 3},
            {(2, 1), (3, 2)},
            id="returns-keys-in-input-orientation",
        ),
    ],
)
def test_small_graphs_exact_result(graph, expected):
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("weight", [1, 0, -2, 2.5])
def test_all_equal_weights_gives_spanning_tree(weight):
    k4 = {(i, j): weight for i in range(4) for j in range(i + 1, 4)}
    result = minimum_spanning_tree(k4)
    assert len(result) == 3
    assert result <= set(k4)
    assert _is_spanning_tree(result, {0, 1, 2, 3})
    assert sum(k4[e] for e in result) == 3 * weight


# ---------------------------------------------------------------------------
# Insertion-order independence (weights distinct -> unique MST)
# ---------------------------------------------------------------------------

_SPEC_ITEMS = [((1, 2), 10), ((2, 3), 15), ((3, 4), 10), ((1, 4), 10)]


@pytest.mark.parametrize(
    "ordering",
    list(itertools.permutations(range(len(_SPEC_ITEMS)))),
)
def test_result_independent_of_insertion_order(ordering):
    graph = dict(_SPEC_ITEMS[i] for i in ordering)
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


# ---------------------------------------------------------------------------
# Structural and contract properties
# ---------------------------------------------------------------------------

def test_returns_set_type():
    result = minimum_spanning_tree({(1, 2): 1})
    assert isinstance(result, set)


def test_empty_input_returns_empty_set():
    result = minimum_spanning_tree({})
    assert result == set()
    assert isinstance(result, set)


def test_does_not_mutate_input():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    keys_before = list(graph.keys())
    values_before = dict(graph)
    minimum_spanning_tree(graph)
    assert list(graph.keys()) == keys_before
    assert graph == values_before


def test_result_is_repeatable():
    graph = _random_connected_graph(7)
    first = minimum_spanning_tree(graph)
    second = minimum_spanning_tree(graph)
    assert first == second


@pytest.mark.parametrize("seed", range(40))
def test_random_graph_matches_brute_force(seed):
    graph = _random_connected_graph(seed)
    expected = _brute_force_mst(graph)
    assert expected is not None
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("seed", range(40))
def test_random_graph_result_is_spanning_tree(seed):
    graph = _random_connected_graph(seed)
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert _is_spanning_tree(result, _vertices(graph))


@pytest.mark.parametrize("seed", range(20))
def test_random_graph_total_weight_is_minimal(seed):
    graph = _random_connected_graph(seed)
    result = minimum_spanning_tree(graph)
    total = sum(graph[e] for e in result)
    expected_total = sum(graph[e] for e in _brute_force_mst(graph))
    assert total == expected_total


# ---------------------------------------------------------------------------
# Larger graphs (boundary / stress), still fast
# ---------------------------------------------------------------------------

def test_long_chain_keeps_every_edge():
    graph = {(i, i + 1): 1000 - i for i in range(999)}
    assert minimum_spanning_tree(graph) == set(graph)


def test_large_cycle_drops_only_heaviest_closing_edge():
    n = 300
    graph = {(i, i + 1): i + 1 for i in range(n - 1)}
    graph[(0, n - 1)] = 10**6
    expected = set(graph) - {(0, n - 1)}
    assert minimum_spanning_tree(graph) == expected


def test_complete_graph_with_abs_difference_weights_gives_path():
    n = 30
    graph = {(i, j): j - i for i in range(n) for j in range(i + 1, n)}
    expected = {(i, i + 1) for i in range(n - 1)}
    assert minimum_spanning_tree(graph) == expected


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_error():
    # The implementation calls `.__getitem__` on its argument, so None fails
    # with AttributeError before any graph logic runs.
    with pytest.raises((TypeError, AttributeError)):
        minimum_spanning_tree(None)


def test_list_input_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree([(1, 2)])


@pytest.mark.parametrize(
    "bad_edge",
    [
        pytest.param((1, 2, 3), id="three-tuple"),
        pytest.param((1,), id="one-tuple"),
        pytest.param((), id="empty-tuple"),
    ],
)
def test_malformed_edge_key_raises_value_error(bad_edge):
    with pytest.raises(ValueError):
        minimum_spanning_tree({bad_edge: 1})


def test_incomparable_weights_raise_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): None, (2, 3): 1})

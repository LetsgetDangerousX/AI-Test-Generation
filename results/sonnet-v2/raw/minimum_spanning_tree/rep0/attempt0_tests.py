import itertools
import random

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def _nodes(graph):
    return {node for edge in graph for node in edge}


def _is_spanning_tree(nodes, edges):
    parent = {node: node for node in nodes}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for u, v in edges:
        root_u, root_v = find(u), find(v)
        if root_u == root_v:
            return False
        parent[root_u] = root_v
    return len(edges) == max(len(nodes) - 1, 0)


def _brute_force_weight(graph):
    nodes = _nodes(graph)
    return min(
        sum(graph[e] for e in combo)
        for combo in itertools.combinations(graph, len(nodes) - 1)
        if _is_spanning_tree(nodes, combo)
    )


def test_docstring_example():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_empty_graph():
    assert minimum_spanning_tree({}) == set()


def test_returns_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 1}), set)


@pytest.mark.parametrize("weight", [-100, -1, 0, 1, 2.5, 10**18])
def test_single_edge(weight):
    assert minimum_spanning_tree({(1, 2): weight}) == {(1, 2)}


def test_self_loop_only():
    assert minimum_spanning_tree({(1, 1): 5}) == set()


def test_cheap_self_loop_is_excluded():
    graph = {(1, 1): -10, (1, 2): 3, (2, 2): 0}
    assert minimum_spanning_tree(graph) == {(1, 2)}


@pytest.mark.parametrize(
    "weights, expected",
    [
        ((1, 2, 3), {(1, 2), (2, 3)}),
        ((1, 3, 2), {(1, 2), (1, 3)}),
        ((3, 1, 2), {(2, 3), (1, 3)}),
        ((-1, -2, -3), {(2, 3), (1, 3)}),
        ((1.5, 1.25, 1.75), {(1, 2), (2, 3)}),
    ],
)
def test_triangle(weights, expected):
    graph = dict(zip([(1, 2), (2, 3), (1, 3)], weights))
    assert minimum_spanning_tree(graph) == expected


def test_all_equal_weights_gives_spanning_tree():
    graph = {edge: 7 for edge in itertools.combinations(range(6), 2)}
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert _is_spanning_tree(set(range(6)), result)


def test_tree_input_returns_every_edge():
    graph = {(1, 2): 100, (1, 3): -5, (3, 4): 50, (3, 5): 0}
    assert minimum_spanning_tree(graph) == set(graph)


def test_heavy_bridge_is_included():
    graph = {
        (1, 2): 1, (2, 3): 2, (1, 3): 3,
        (4, 5): 1, (5, 6): 2, (4, 6): 3,
        (3, 4): 1000,
    }
    expected = {(1, 2), (2, 3), (4, 5), (5, 6), (3, 4)}
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize(
    "cycle_edge", [(1, 3), (1, 4), (2, 3), (2, 4), (3, 1), (4, 2)]
)
def test_merged_groups_reject_later_cycle_edges(cycle_edge):
    graph = {(1, 2): 1, (3, 4): 2, (2, 3) if cycle_edge != (2, 3) else (1, 4): 3}
    expected = set(graph)
    graph[cycle_edge] = 4
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("u", [1, 2, 3, 4])
@pytest.mark.parametrize("v", [5, 6, 7, 8])
def test_large_group_merge_updates_every_member(u, v):
    tree = {
        (1, 2): 1, (3, 4): 2, (2, 3): 3,
        (5, 6): 4, (7, 8): 5, (6, 7): 6,
        (4, 5): 7,
    }
    graph = dict(tree)
    graph.setdefault((u, v), 8)
    assert minimum_spanning_tree(graph) == set(tree)


def test_insertion_order_does_not_override_weight():
    graph = {(1, 3): 30, (2, 3): 20, (1, 2): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_edge_orientation_is_preserved():
    graph = {(2, 1): 1, (3, 2): 2, (1, 3): 3}
    assert minimum_spanning_tree(graph) == {(2, 1), (3, 2)}


def test_both_orientations_picks_lighter():
    graph = {(1, 2): 5, (2, 1): 3}
    assert minimum_spanning_tree(graph) == {(2, 1)}


def test_string_nodes():
    graph = {("a", "b"): 4, ("b", "c"): 1, ("a", "c"): 2, ("c", "d"): 9}
    expected = {("b", "c"), ("a", "c"), ("c", "d")}
    assert minimum_spanning_tree(graph) == expected


def test_tuple_nodes_including_zero_coordinates():
    graph = {
        ((0, 0), (0, 1)): 1,
        ((0, 1), (1, 1)): 2,
        ((1, 1), (1, 0)): 3,
        ((1, 0), (0, 0)): 4,
    }
    expected = set(graph) - {((1, 0), (0, 0))}
    assert minimum_spanning_tree(graph) == expected


def test_input_is_not_mutated():
    graph = {(1, 2): 3, (2, 3): 1, (1, 3): 2}
    original = list(graph.items())
    minimum_spanning_tree(graph)
    assert list(graph.items()) == original


def test_repeated_calls_are_independent():
    first = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    assert minimum_spanning_tree(first) == {(1, 2), (2, 3)}
    assert minimum_spanning_tree(first) == {(1, 2), (2, 3)}
    assert minimum_spanning_tree({(1, 3): 1}) == {(1, 3)}


def test_long_path_with_extra_heavy_edges():
    path = {(i, i + 1): i for i in range(300)}
    graph = dict(path)
    graph.update({(0, i): 1000 + i for i in range(2, 301)})
    assert minimum_spanning_tree(graph) == set(path)


@pytest.mark.parametrize("seed", range(40))
def test_random_graphs_match_brute_force(seed):
    rng = random.Random(seed)
    size = rng.randint(2, 6)
    order = list(range(size))
    rng.shuffle(order)
    edges = [(order[rng.randrange(i)], order[i]) for i in range(1, size)]
    for a, b in itertools.combinations(range(size), 2):
        if (a, b) not in edges and (b, a) not in edges and rng.random() < 0.5:
            edges.append((a, b))
    rng.shuffle(edges)
    graph = {edge: rng.randint(-5, 10) for edge in edges}

    result = minimum_spanning_tree(graph)

    assert result <= set(graph)
    assert _is_spanning_tree(_nodes(graph), result)
    assert sum(graph[e] for e in result) == _brute_force_weight(graph)


@pytest.mark.parametrize("bad_edge", [(1,), (1, 2, 3)])
def test_malformed_edge_raises_value_error(bad_edge):
    with pytest.raises(ValueError):
        minimum_spanning_tree({bad_edge: 1})


def test_incomparable_weights_raise_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): 1, (2, 3): "heavy"})


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        minimum_spanning_tree(None)

import random
from itertools import combinations

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def is_spanning_tree(edges, nodes):
    nodes = set(nodes)
    if len(edges) != len(nodes) - 1:
        return False
    start = next(iter(nodes))
    seen = {start}
    stack = [start]
    while stack:
        current = stack.pop()
        for u, v in edges:
            for a, b in ((u, v), (v, u)):
                if a == current and b not in seen:
                    seen.add(b)
                    stack.append(b)
    return seen == nodes


def brute_force_weight(graph, nodes):
    return min(
        sum(graph[e] for e in subset)
        for subset in combinations(graph, len(nodes) - 1)
        if is_spanning_tree(subset, nodes)
    )


def test_docstring_example():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_empty_graph():
    assert minimum_spanning_tree({}) == set()


def test_return_type_is_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 1}), set)


@pytest.mark.parametrize("weight", [-5, 0, 1, 2.5, 10**18])
def test_single_edge(weight):
    assert minimum_spanning_tree({(1, 2): weight}) == {(1, 2)}


def test_self_loop_only():
    assert minimum_spanning_tree({(1, 1): 1}) == set()


def test_cheap_self_loop_is_excluded():
    graph = {(1, 1): -10, (1, 2): 5, (2, 2): 0}
    assert minimum_spanning_tree(graph) == {(1, 2)}


@pytest.mark.parametrize(
    "weights, expected",
    [
        ((1, 2, 3), {(1, 2), (2, 3)}),
        ((3, 1, 2), {(2, 3), (1, 3)}),
        ((2, 3, 1), {(1, 2), (1, 3)}),
        ((-1, -2, -3), {(2, 3), (1, 3)}),
        ((0, 5, -5), {(1, 2), (1, 3)}),
        ((1.2, 1.1, 1.15), {(2, 3), (1, 3)}),
    ],
)
def test_triangle(weights, expected):
    graph = dict(zip([(1, 2), (2, 3), (1, 3)], weights))
    assert minimum_spanning_tree(graph) == expected


def test_tree_input_returns_all_edges():
    graph = {(1, 2): 9, (2, 3): 1, (2, 4): 7, (4, 5): 3}
    assert minimum_spanning_tree(graph) == set(graph)


def test_insertion_order_does_not_override_weight():
    graph = {(1, 3): 30, (2, 3): 20, (1, 2): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_edge_orientation_is_preserved():
    graph = {(2, 1): 1, (3, 2): 2, (3, 1): 3}
    assert minimum_spanning_tree(graph) == {(2, 1), (3, 2)}


@pytest.mark.parametrize("bridge", [(1, 3), (1, 4), (2, 3), (2, 4),
                                    (3, 1), (4, 1), (3, 2), (4, 2)])
def test_merging_two_components_prevents_later_cycles(bridge):
    graph = {(1, 2): 1, (3, 4): 2, bridge: 3}
    extra = [(a, b) for a in (1, 2) for b in (3, 4)
             if (a, b) != bridge and (b, a) != bridge]
    for weight, edge in enumerate(extra, start=4):
        graph[edge] = weight
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), bridge}


def test_merging_large_components_updates_all_members():
    graph = {
        (1, 2): 1,
        (3, 4): 2,
        (5, 6): 3,
        (7, 8): 4,
        (2, 3): 5,
        (6, 7): 6,
        (4, 5): 7,
        (1, 8): 8,
        (2, 7): 9,
        (3, 6): 10,
        (1, 4): 11,
        (5, 8): 12,
    }
    expected = {(1, 2), (3, 4), (5, 6), (7, 8), (2, 3), (6, 7), (4, 5)}
    assert minimum_spanning_tree(graph) == expected


def test_expensive_bridge_is_required():
    graph = {
        (1, 2): 1, (2, 3): 1.5, (1, 3): 2,
        (4, 5): 1, (5, 6): 1.5, (4, 6): 2,
        (3, 4): 100,
    }
    expected = {(1, 2), (2, 3), (4, 5), (5, 6), (3, 4)}
    assert minimum_spanning_tree(graph) == expected


def test_string_nodes():
    graph = {("a", "b"): 4, ("b", "c"): 1, ("a", "c"): 2}
    assert minimum_spanning_tree(graph) == {("b", "c"), ("a", "c")}


def test_tuple_nodes():
    a, b, c = (0, 0), (0, 1), (1, 1)
    graph = {(a, b): 1, (b, c): 2, (a, c): 3}
    assert minimum_spanning_tree(graph) == {(a, b), (b, c)}


@pytest.mark.parametrize("size", [3, 4, 6])
def test_all_equal_weights_gives_spanning_tree(size):
    nodes = range(size)
    graph = {edge: 7 for edge in combinations(nodes, 2)}
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert is_spanning_tree(result, nodes)


def test_input_is_not_mutated():
    graph = {(1, 2): 3, (2, 3): 1, (1, 3): 2}
    original = list(graph.items())
    minimum_spanning_tree(graph)
    assert list(graph.items()) == original


def test_repeated_calls_are_independent():
    assert minimum_spanning_tree({(1, 2): 1}) == {(1, 2)}
    assert minimum_spanning_tree({(1, 2): 1}) == {(1, 2)}


def test_long_path_with_expensive_shortcuts():
    path = {(i, i + 1): 1 for i in range(100)}
    shortcuts = {(i, i + 2): 2 for i in range(99)}
    graph = {**shortcuts, **path}
    assert minimum_spanning_tree(graph) == set(path)


@pytest.mark.parametrize("seed", range(30))
def test_random_graphs_match_brute_force(seed):
    rng = random.Random(seed)
    nodes = list(range(6))
    rng.shuffle(nodes)
    graph = {
        (nodes[i], nodes[rng.randrange(i)]): rng.randint(-5, 20)
        for i in range(1, len(nodes))
    }
    for u, v in combinations(range(6), 2):
        if (u, v) not in graph and (v, u) not in graph and rng.random() < 0.5:
            graph[(u, v)] = rng.randint(-5, 20)
    items = list(graph.items())
    rng.shuffle(items)
    graph = dict(items)

    result = minimum_spanning_tree(graph)

    assert result <= set(graph)
    assert is_spanning_tree(result, nodes)
    assert sum(graph[e] for e in result) == brute_force_weight(graph, nodes)


@pytest.mark.parametrize("bad_key", [(1,), (1, 2, 3)])
def test_edge_that_is_not_a_pair_raises(bad_key):
    with pytest.raises(ValueError):
        minimum_spanning_tree({bad_key: 1})


def test_incomparable_weights_raise():
    with pytest.raises(TypeError):
        minimum_spanning_tree({(1, 2): 1, (2, 3): "heavy"})

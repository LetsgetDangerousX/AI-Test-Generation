import random
from itertools import combinations

import pytest

from minimum_spanning_tree import minimum_spanning_tree


def is_spanning_tree(edges, graph):
    nodes = {node for edge in graph for node in edge}
    if len(edges) != len(nodes) - 1:
        return False
    parent = {node: node for node in nodes}

    def find(node):
        while parent[node] != node:
            node = parent[node]
        return node

    for u, v in edges:
        root_u, root_v = find(u), find(v)
        if root_u == root_v:
            return False
        parent[root_u] = root_v
    return True


def total_weight(edges, graph):
    return sum(graph[edge] for edge in edges)


def brute_force_weight(graph):
    size = len({node for edge in graph for node in edge}) - 1
    return min(
        total_weight(subset, graph)
        for subset in combinations(graph, size)
        if is_spanning_tree(subset, graph)
    )


def test_docstring_example():
    graph = {(1, 2): 10, (2, 3): 15, (3, 4): 10, (1, 4): 10}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (1, 4)}


def test_empty_graph():
    assert minimum_spanning_tree({}) == set()


@pytest.mark.parametrize("weight", [-5, 0, 7, 2.5])
def test_single_edge(weight):
    assert minimum_spanning_tree({(1, 2): weight}) == {(1, 2)}


def test_return_type_is_set():
    assert isinstance(minimum_spanning_tree({(1, 2): 1}), set)


def test_self_loop_only():
    assert minimum_spanning_tree({(1, 1): 1}) == set()


def test_cheap_self_loop_is_excluded():
    graph = {(1, 1): -10, (1, 2): 5, (2, 2): 0}
    assert minimum_spanning_tree(graph) == {(1, 2)}


@pytest.mark.parametrize(
    "graph, expected",
    [
        ({(1, 2): 1, (2, 3): 2, (1, 3): 3}, {(1, 2), (2, 3)}),
        ({(1, 2): 3, (2, 3): 2, (1, 3): 1}, {(2, 3), (1, 3)}),
        ({(1, 2): 2, (2, 3): 3, (1, 3): 1}, {(1, 2), (1, 3)}),
        ({(1, 2): -1, (2, 3): -2, (1, 3): -3}, {(2, 3), (1, 3)}),
        ({(1, 2): 0.3, (2, 3): 0.1, (1, 3): 0.2}, {(2, 3), (1, 3)}),
    ],
)
def test_triangle(graph, expected):
    assert minimum_spanning_tree(graph) == expected


def test_insertion_order_does_not_override_weight():
    graph = {(1, 3): 100, (1, 2): 1, (2, 3): 2}
    assert minimum_spanning_tree(graph) == {(1, 2), (2, 3)}


def test_tree_input_keeps_all_edges():
    graph = {(1, 2): 9, (1, 3): 1, (3, 4): 50, (3, 5): -2}
    assert minimum_spanning_tree(graph) == set(graph)


def test_edge_orientation_is_preserved():
    graph = {(2, 1): 1, (3, 2): 2, (3, 1): 3}
    assert minimum_spanning_tree(graph) == {(2, 1), (3, 2)}


def test_string_nodes():
    graph = {("a", "b"): 4, ("b", "c"): 1, ("a", "c"): 2}
    assert minimum_spanning_tree(graph) == {("b", "c"), ("a", "c")}


def test_tuple_nodes():
    a, b, c = (0, 0), (0, 1), (1, 0)
    graph = {(a, b): 1, (b, c): 3, (a, c): 2}
    assert minimum_spanning_tree(graph) == {(a, b), (a, c)}


def test_merge_two_components_then_reject_cycle():
    graph = {(1, 2): 1, (3, 4): 2, (2, 3): 3, (1, 4): 4}
    assert minimum_spanning_tree(graph) == {(1, 2), (3, 4), (2, 3)}


@pytest.mark.parametrize("bridge", [(1, 4), (4, 1), (3, 6), (6, 3), (2, 5)])
def test_merging_large_components_updates_every_member(bridge):
    graph = {
        (1, 2): 1,
        (2, 3): 2,
        (4, 5): 3,
        (5, 6): 4,
        bridge: 5,
        (1, 6): 6,
        (3, 4): 7,
        (2, 6): 8,
        (1, 5): 9,
    }
    expected = {(1, 2), (2, 3), (4, 5), (5, 6), bridge}
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("bridge", [(1, 5), (5, 1)])
def test_merging_unequal_components(bridge):
    graph = {
        (1, 2): 1,
        (3, 4): 2,
        (4, 5): 3,
        (5, 6): 4,
        bridge: 5,
        (2, 3): 6,
        (2, 6): 7,
    }
    expected = {(1, 2), (3, 4), (4, 5), (5, 6), bridge}
    assert minimum_spanning_tree(graph) == expected


def test_expensive_bridge_is_required():
    graph = {
        (1, 2): 1, (2, 3): 1, (1, 3): 1,
        (4, 5): 1, (5, 6): 1, (4, 6): 1,
        (3, 4): 1000,
    }
    result = minimum_spanning_tree(graph)
    assert (3, 4) in result
    assert is_spanning_tree(result, graph)
    assert total_weight(result, graph) == 1004


@pytest.mark.parametrize("size", [3, 4, 5, 6])
def test_complete_graph_with_equal_weights(size):
    graph = {edge: 7 for edge in combinations(range(size), 2)}
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert is_spanning_tree(result, graph)
    assert total_weight(result, graph) == 7 * (size - 1)


def test_long_cycle_drops_heaviest_edge():
    graph = {(i, i + 1): i for i in range(200)}
    graph[(200, 0)] = 1000
    expected = {(i, i + 1) for i in range(200)}
    assert minimum_spanning_tree(graph) == expected


@pytest.mark.parametrize("seed", range(30))
def test_random_graphs_match_brute_force(seed):
    rng = random.Random(seed)
    size = rng.randint(2, 6)
    edges = [(rng.randrange(node), node) for node in range(1, size)]
    edges += [e for e in combinations(range(size), 2)
              if e not in edges and rng.random() < 0.5]
    rng.shuffle(edges)
    graph = {edge: rng.randint(-5, 10) for edge in edges}
    result = minimum_spanning_tree(graph)
    assert result <= set(graph)
    assert is_spanning_tree(result, graph)
    assert total_weight(result, graph) == brute_force_weight(graph)


def test_input_is_not_mutated():
    graph = {(1, 2): 3, (2, 3): 1, (1, 3): 2}
    original = list(graph.items())
    minimum_spanning_tree(graph)
    assert list(graph.items()) == original


def test_no_state_shared_between_calls():
    graph = {(1, 2): 1, (2, 3): 2, (1, 3): 3}
    first = minimum_spanning_tree(graph)
    second = minimum_spanning_tree(graph)
    assert first == second == {(1, 2), (2, 3)}
    assert first is not second

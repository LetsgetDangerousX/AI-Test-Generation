import itertools
import random

import pytest

from shortest_paths import shortest_paths

INF = float("inf")


def reverse_chain(length, weight):
    """Chain 0 -> 1 -> ... -> length, with edges listed from the far end."""
    return {(i, i + 1): weight for i in reversed(range(length))}


def test_docstring_example():
    graph = {
        ("A", "B"): 3,
        ("A", "C"): 3,
        ("A", "F"): 5,
        ("C", "B"): -2,
        ("C", "D"): 7,
        ("C", "E"): 4,
        ("D", "E"): -5,
        ("E", "F"): -1,
    }
    assert shortest_paths("A", graph) == {
        "A": 0, "B": 1, "C": 3, "D": 10, "E": 5, "F": 4
    }


def test_empty_graph_contains_only_source():
    assert shortest_paths("A", {}) == {"A": 0}


@pytest.mark.parametrize("weight", [-1000000, -7, -1, 0, 1, 7, 10**12])
def test_single_edge(weight):
    assert shortest_paths("A", {("A", "B"): weight}) == {"A": 0, "B": weight}


def test_float_weights():
    graph = {("A", "B"): 1.5, ("B", "C"): -0.25, ("A", "C"): 2.0}
    assert shortest_paths("A", graph) == {"A": 0, "B": 1.5, "C": 1.25}


@pytest.mark.parametrize("length", [1, 2, 3, 4, 10, 50])
@pytest.mark.parametrize("weight", [2, -3])
def test_reverse_ordered_chain_needs_all_relaxation_rounds(length, weight):
    result = shortest_paths(0, reverse_chain(length, weight))
    assert result == {i: i * weight for i in range(length + 1)}


@pytest.mark.parametrize(
    "order",
    list(itertools.permutations([("A", "B"), ("B", "C"), ("C", "D")])),
)
def test_result_independent_of_edge_order(order):
    weights = {("A", "B"): 4, ("B", "C"): -2, ("C", "D"): 5}
    graph = {edge: weights[edge] for edge in order}
    assert shortest_paths("A", graph) == {"A": 0, "B": 4, "C": 2, "D": 7}


def test_longer_path_with_lower_weight_wins():
    graph = {
        ("C", "D"): 1,
        ("B", "C"): 1,
        ("A", "B"): 1,
        ("A", "D"): 10,
    }
    assert shortest_paths("A", graph) == {"A": 0, "B": 1, "C": 2, "D": 3}


def test_direct_edge_wins_over_longer_path():
    graph = {("A", "B"): 5, ("B", "C"): 5, ("A", "C"): 3}
    assert shortest_paths("A", graph) == {"A": 0, "B": 5, "C": 3}


def test_negative_edge_makes_costlier_first_step_better():
    graph = {("A", "B"): 2, ("A", "C"): 5, ("C", "B"): -4, ("B", "D"): 1}
    assert shortest_paths("A", graph) == {"A": 0, "B": 1, "C": 5, "D": 2}


def test_improvement_propagates_to_descendants():
    graph = {
        ("C", "D"): 1,
        ("B", "C"): 1,
        ("A", "B"): 10,
        ("A", "E"): 20,
        ("E", "B"): -18,
    }
    assert shortest_paths("A", graph) == {
        "A": 0, "B": 2, "C": 3, "D": 4, "E": 20
    }


@pytest.mark.parametrize("back_weight", [-3, 0, 4])
def test_non_negative_cycle_through_source(back_weight):
    graph = {("A", "B"): 3, ("B", "A"): back_weight}
    assert shortest_paths("A", graph) == {"A": 0, "B": 3}


@pytest.mark.parametrize("loop_weight", [0, 5])
def test_non_negative_self_loops(loop_weight):
    graph = {
        ("A", "A"): loop_weight,
        ("A", "B"): 2,
        ("B", "B"): loop_weight,
    }
    assert shortest_paths("A", graph) == {"A": 0, "B": 2}


def test_zero_weight_cycle_away_from_source():
    graph = {("A", "B"): 4, ("B", "C"): -2, ("C", "B"): 2}
    assert shortest_paths("A", graph) == {"A": 0, "B": 4, "C": 2}


@pytest.mark.parametrize("weights", [(1, 1), (-2, 3), (0, 0)])
def test_unreachable_cycle_is_infinite(weights):
    graph = {
        ("A", "B"): 1,
        ("C", "D"): weights[0],
        ("D", "C"): weights[1],
    }
    assert shortest_paths("A", graph) == {"A": 0, "B": 1, "C": INF, "D": INF}


def test_unreachable_component_with_edge_into_reachable_node():
    graph = {
        ("C", "C"): 1,
        ("C", "B"): -100,
        ("A", "B"): 6,
    }
    assert shortest_paths("A", graph) == {"A": 0, "B": 6, "C": INF}


def test_source_absent_from_edges():
    graph = {("B", "C"): 1, ("C", "B"): 1}
    assert shortest_paths("A", graph) == {"A": 0, "B": INF, "C": INF}


def test_source_in_middle_of_cycle():
    graph = {("A", "B"): 1, ("B", "C"): 2, ("C", "A"): 3}
    assert shortest_paths("B", graph) == {"B": 0, "C": 2, "A": 5}


@pytest.mark.parametrize("source", [0, "", None, ("x", 1)])
def test_various_source_ids(source):
    graph = {(source, "t"): 8}
    assert shortest_paths(source, graph) == {source: 0, "t": 8}


def test_tuple_node_ids():
    graph = {((0, 0), (0, 1)): 2, ((0, 1), (1, 1)): 3}
    assert shortest_paths((0, 0), graph) == {
        (0, 0): 0, (0, 1): 2, (1, 1): 5
    }


def test_input_is_not_mutated():
    graph = {("A", "B"): 3, ("B", "C"): -1}
    original = list(graph.items())
    shortest_paths("A", graph)
    assert list(graph.items()) == original


def test_repeated_calls_are_independent():
    graph = {("A", "B"): 3, ("B", "A"): 4}
    assert shortest_paths("A", graph) == {"A": 0, "B": 3}
    assert shortest_paths("B", graph) == {"A": 4, "B": 0}
    assert shortest_paths("A", graph) == {"A": 0, "B": 3}


@pytest.mark.parametrize("seed", range(30))
def test_random_graphs_with_known_distances(seed):
    rng = random.Random(seed)
    size = rng.randint(2, 9)
    distance = [0] + [rng.randint(-20, 20) for _ in range(size - 1)]

    graph = {}
    # Tight edges form a spanning tree that realises each chosen distance.
    for node in range(1, size):
        parent = rng.randrange(node)
        graph[(parent, node)] = distance[node] - distance[parent]
    # Extra edges never offer a shorter route and create no negative cycle.
    for u in range(size):
        for v in range(size):
            if (u, v) not in graph and rng.random() < 0.4:
                graph[(u, v)] = distance[v] - distance[u] + rng.randint(0, 10)

    edges = list(graph.items())
    rng.shuffle(edges)

    assert shortest_paths(0, dict(edges)) == dict(enumerate(distance))

import itertools
import random

import pytest

from shortest_paths import shortest_paths

INF = float("inf")


def test_spec_example():
    weights = {
        ("A", "B"): 3,
        ("A", "C"): 3,
        ("A", "F"): 5,
        ("C", "B"): -2,
        ("C", "D"): 7,
        ("C", "E"): 4,
        ("D", "E"): -5,
        ("E", "F"): -1,
    }
    assert shortest_paths("A", weights) == {
        "A": 0,
        "B": 1,
        "C": 3,
        "D": 10,
        "E": 5,
        "F": 4,
    }


def test_empty_graph_contains_only_source():
    assert shortest_paths("A", {}) == {"A": 0}


@pytest.mark.parametrize("weight", [-7, -1, 0, 1, 7, 10**12, -(10**12)])
def test_single_edge(weight):
    assert shortest_paths("A", {("A", "B"): weight}) == {"A": 0, "B": weight}


def test_float_weights():
    weights = {("A", "B"): 1.5, ("B", "C"): -0.25, ("A", "C"): 2.0}
    assert shortest_paths("A", weights) == {"A": 0, "B": 1.5, "C": 1.25}


def test_direct_edge_is_shortest():
    weights = {("A", "B"): 1, ("B", "C"): 5, ("A", "C"): 2}
    assert shortest_paths("A", weights) == {"A": 0, "B": 1, "C": 2}


def test_longer_path_is_shortest():
    weights = {
        ("A", "D"): 10,
        ("A", "B"): 1,
        ("B", "C"): 1,
        ("C", "D"): 1,
    }
    assert shortest_paths("A", weights) == {"A": 0, "B": 1, "C": 2, "D": 3}


def test_negative_edge_improves_already_reached_node():
    weights = {
        ("A", "B"): 2,
        ("A", "C"): 5,
        ("C", "B"): -10,
        ("B", "D"): 1,
    }
    assert shortest_paths("A", weights) == {"A": 0, "B": -5, "C": 5, "D": -4}


def test_all_negative_dag():
    weights = {("A", "B"): -1, ("B", "C"): -2, ("A", "C"): -1}
    assert shortest_paths("A", weights) == {"A": 0, "B": -1, "C": -3}


@pytest.mark.parametrize("length", [1, 2, 3, 4, 10, 50])
def test_chain_with_edges_in_reverse_order(length):
    weights = {(i, i + 1): 1 for i in reversed(range(length))}
    expected = {i: i for i in range(length + 1)}
    assert shortest_paths(0, weights) == expected


@pytest.mark.parametrize("length", [2, 5, 20])
def test_negative_chain_in_reverse_order_beats_direct_edges(length):
    weights = {(0, i): 100 for i in range(2, length + 1)}
    weights.update({(i, i + 1): -1 for i in reversed(range(length))})
    expected = {i: -i for i in range(length + 1)}
    assert shortest_paths(0, weights) == expected


@pytest.mark.parametrize(
    "order",
    list(itertools.permutations([
        (("A", "B"), 4),
        (("B", "C"), -2),
        (("C", "D"), 3),
        (("A", "D"), 9),
    ])),
)
def test_result_independent_of_edge_order(order):
    assert shortest_paths("A", dict(order)) == {
        "A": 0,
        "B": 4,
        "C": 2,
        "D": 5,
    }


def test_positive_cycle():
    weights = {("A", "B"): 2, ("B", "C"): 3, ("C", "A"): 4}
    assert shortest_paths("A", weights) == {"A": 0, "B": 2, "C": 5}


def test_zero_weight_cycle():
    weights = {("A", "B"): 1, ("B", "C"): -1, ("C", "A"): 0}
    assert shortest_paths("A", weights) == {"A": 0, "B": 1, "C": 0}


def test_cycle_with_negative_edge_but_positive_total():
    weights = {("A", "B"): 5, ("B", "C"): -3, ("C", "B"): 4}
    assert shortest_paths("A", weights) == {"A": 0, "B": 5, "C": 2}


@pytest.mark.parametrize("loop_weight", [0, 3])
def test_non_negative_self_loop_on_source(loop_weight):
    weights = {("A", "A"): loop_weight, ("A", "B"): 2}
    assert shortest_paths("A", weights) == {"A": 0, "B": 2}


def test_non_negative_self_loop_on_other_node():
    weights = {("A", "B"): 2, ("B", "B"): 1}
    assert shortest_paths("A", weights) == {"A": 0, "B": 2}


def test_incoming_edge_to_source_keeps_source_zero():
    weights = {("A", "B"): 1, ("B", "A"): 1}
    assert shortest_paths("A", weights) == {"A": 0, "B": 1}


def test_edges_are_directed():
    weights = {("A", "B"): 10, ("B", "C"): 1, ("C", "A"): 1}
    assert shortest_paths("B", weights) == {"A": 2, "B": 0, "C": 1}


def test_source_in_middle_of_cycle_with_unreachable_branch():
    weights = {
        ("X", "Y"): 1,
        ("Y", "X"): 1,
        ("A", "B"): 2,
        ("X", "B"): -50,
    }
    assert shortest_paths("A", weights) == {
        "A": 0,
        "B": 2,
        "X": INF,
        "Y": INF,
    }


def test_unreachable_cycle_with_negative_edge_stays_infinite():
    weights = {("X", "Y"): -5, ("Y", "X"): 6}
    assert shortest_paths("A", weights) == {"A": 0, "X": INF, "Y": INF}


def test_sink_source_leaves_other_nodes_infinite():
    weights = {("A", "B"): 1, ("B", "A"): 1, ("A", "C"): 1}
    assert shortest_paths("C", weights) == {"A": INF, "B": INF, "C": 0}


@pytest.mark.parametrize(
    "source, middle, end",
    [
        (0, 1, 2),
        ((0, 0), (0, 1), (1, 1)),
        ("", "middle", "end"),
        (None, False, "x"),
    ],
)
def test_various_hashable_node_ids(source, middle, end):
    weights = {(source, middle): 2, (middle, end): 3}
    assert shortest_paths(source, weights) == {source: 0, middle: 2, end: 5}


def test_input_is_not_mutated():
    weights = {("A", "B"): 3, ("B", "C"): -1}
    original = dict(weights)
    shortest_paths("A", weights)
    assert weights == original


def test_repeated_calls_are_independent():
    weights = {("A", "B"): 3, ("B", "A"): 4}
    assert shortest_paths("A", weights) == {"A": 0, "B": 3}
    assert shortest_paths("B", weights) == {"A": 4, "B": 0}
    assert shortest_paths("A", weights) == {"A": 0, "B": 3}


def _all_path_minimums(node_count, weights):
    best = {node: INF for node in range(node_count)}

    def walk(node, total):
        best[node] = min(best[node], total)
        for (u, v), w in weights.items():
            if u == node:
                walk(v, total + w)

    walk(0, 0)
    return best


@pytest.mark.parametrize("seed", range(25))
def test_random_dags_match_exhaustive_search(seed):
    rng = random.Random(seed)
    node_count = 7
    edges = {}
    for v in range(1, node_count):
        edges[(rng.randrange(v), v)] = rng.randint(-10, 10)
        for u in range(v):
            if rng.random() < 0.4:
                edges[(u, v)] = rng.randint(-10, 10)
    items = list(edges.items())
    rng.shuffle(items)
    weights = dict(items)
    assert shortest_paths(0, weights) == _all_path_minimums(node_count, weights)

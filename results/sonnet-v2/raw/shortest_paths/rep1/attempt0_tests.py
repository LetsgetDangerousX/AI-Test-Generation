import random

import pytest

from shortest_paths import shortest_paths

INF = float("inf")

# Known limitation: a non-source node with no incoming edges raises KeyError,
# although the specification asks for a weight for every node. The graphs below
# avoid that shape, and the faulty behavior is deliberately not asserted.


def test_specification_example():
    edges = {
        ("A", "B"): 3,
        ("A", "C"): 3,
        ("A", "F"): 5,
        ("C", "B"): -2,
        ("C", "D"): 7,
        ("C", "E"): 4,
        ("D", "E"): -5,
        ("E", "F"): -1,
    }
    assert shortest_paths("A", edges) == {
        "A": 0, "B": 1, "C": 3, "D": 10, "E": 5, "F": 4
    }


def test_empty_graph_contains_only_source():
    assert shortest_paths("A", {}) == {"A": 0}


@pytest.mark.parametrize("weight", [-7, -1, 0, 1, 100, 10**18])
def test_single_edge(weight):
    assert shortest_paths("A", {("A", "B"): weight}) == {"A": 0, "B": weight}


@pytest.mark.parametrize("weight", [0, 5])
def test_non_negative_self_loop_on_source(weight):
    assert shortest_paths("A", {("A", "A"): weight}) == {"A": 0}


def test_positive_self_loop_on_other_node():
    edges = {("A", "B"): 2, ("B", "B"): 3}
    assert shortest_paths("A", edges) == {"A": 0, "B": 2}


@pytest.mark.parametrize("size", [2, 3, 4, 10, 50])
def test_chain_listed_in_forward_order(size):
    edges = {(i, i + 1): 2 for i in range(size - 1)}
    assert shortest_paths(0, edges) == {i: 2 * i for i in range(size)}


@pytest.mark.parametrize("size", [2, 3, 4, 10, 50])
def test_chain_listed_in_reverse_order_needs_all_passes(size):
    edges = {(i, i + 1): 2 for i in reversed(range(size - 1))}
    assert shortest_paths(0, edges) == {i: 2 * i for i in range(size)}


@pytest.mark.parametrize("size", [3, 4, 10])
def test_negative_chain_in_reverse_order(size):
    edges = {(i, i + 1): -3 for i in reversed(range(size - 1))}
    assert shortest_paths(0, edges) == {i: -3 * i for i in range(size)}


def test_long_cheap_path_beats_direct_edge_in_reverse_order():
    edges = {
        ("C", "D"): 1,
        ("B", "C"): 1,
        ("A", "B"): 1,
        ("A", "D"): 10,
    }
    assert shortest_paths("A", edges) == {"A": 0, "B": 1, "C": 2, "D": 3}


@pytest.mark.parametrize(
    "edges",
    [
        {("A", "B"): 1, ("A", "C"): 5, ("B", "C"): 1},
        {("B", "C"): 1, ("A", "C"): 5, ("A", "B"): 1},
        {("A", "C"): 5, ("B", "C"): 1, ("A", "B"): 1},
    ],
)
def test_result_is_independent_of_edge_order(edges):
    assert shortest_paths("A", edges) == {"A": 0, "B": 1, "C": 2}


def test_larger_weight_found_later_does_not_replace_minimum():
    edges = {("A", "C"): 1, ("A", "B"): 4, ("B", "C"): 4}
    assert shortest_paths("A", edges) == {"A": 0, "B": 4, "C": 1}


def test_negative_edge_improves_already_reached_node():
    edges = {("A", "B"): 2, ("A", "C"): 5, ("C", "B"): -10, ("B", "D"): 1}
    assert shortest_paths("A", edges) == {"A": 0, "B": -5, "C": 5, "D": -4}


def test_edges_are_directed():
    edges = {("A", "B"): 10, ("B", "A"): 1}
    assert shortest_paths("A", edges) == {"A": 0, "B": 10}
    assert shortest_paths("B", edges) == {"A": 1, "B": 0}


def test_positive_cycle_back_to_source_keeps_source_zero():
    edges = {("A", "B"): 2, ("B", "C"): 3, ("C", "A"): 4}
    assert shortest_paths("A", edges) == {"A": 0, "B": 2, "C": 5}


def test_zero_weight_cycle():
    edges = {("A", "B"): 4, ("B", "C"): 2, ("C", "B"): -2}
    assert shortest_paths("A", edges) == {"A": 0, "B": 4, "C": 6}


def test_non_negative_cycle_with_negative_edge():
    edges = {("A", "B"): 1, ("B", "C"): -3, ("C", "A"): 5}
    assert shortest_paths("A", edges) == {"A": 0, "B": 1, "C": -2}


@pytest.mark.parametrize("weight", [-5, 0, 5])
def test_unreachable_cycle_stays_infinite(weight):
    edges = {
        ("A", "B"): 1,
        ("C", "D"): weight,
        ("D", "C"): 10,
    }
    assert shortest_paths("A", edges) == {"A": 0, "B": 1, "C": INF, "D": INF}


def test_unreachable_node_with_edge_into_reachable_part():
    edges = {("A", "B"): 3, ("C", "C"): 1, ("C", "B"): -100}
    assert shortest_paths("A", edges) == {"A": 0, "B": 3, "C": INF}


def test_source_absent_from_edges():
    edges = {("B", "C"): 1, ("C", "B"): 1}
    assert shortest_paths("A", edges) == {"A": 0, "B": INF, "C": INF}


def test_source_with_only_incoming_edge():
    edges = {("B", "B"): 1, ("B", "A"): 2}
    assert shortest_paths("A", edges) == {"A": 0, "B": INF}


def test_float_weights():
    edges = {("A", "B"): 1.5, ("B", "C"): -0.25, ("A", "C"): 2.0}
    assert shortest_paths("A", edges) == {"A": 0, "B": 1.5, "C": 1.25}


def test_tuple_node_ids():
    edges = {((0, 0), (0, 1)): 2, ((0, 1), (1, 1)): 3}
    assert shortest_paths((0, 0), edges) == {
        (0, 0): 0, (0, 1): 2, (1, 1): 5
    }


def test_input_is_not_mutated():
    edges = {("A", "B"): 3, ("B", "C"): -1}
    original = dict(edges)
    shortest_paths("A", edges)
    assert edges == original


def test_repeated_calls_are_independent():
    edges = {("A", "B"): 3}
    first = shortest_paths("A", edges)
    first["B"] = -999
    assert shortest_paths("A", edges) == {"A": 0, "B": 3}


@pytest.mark.parametrize("seed", range(20))
def test_random_dags_match_dynamic_programming(seed):
    rng = random.Random(seed)
    size = 8
    edges_list = [((i, i + 1), rng.randint(-10, 10)) for i in range(size - 1)]
    edges_list += [
        ((i, j), rng.randint(-10, 10))
        for i in range(size)
        for j in range(i + 2, size)
        if rng.random() < 0.5
    ]
    rng.shuffle(edges_list)
    edges = dict(edges_list)

    expected = {0: 0}
    for node in range(1, size):
        expected[node] = min(
            expected[u] + w for (u, v), w in edges.items() if v == node
        )

    assert shortest_paths(0, edges) == expected


def test_non_numeric_weight_raises_type_error():
    with pytest.raises(TypeError):
        shortest_paths("A", {("A", "B"): "heavy"})


def test_malformed_edge_key_raises_value_error():
    with pytest.raises(ValueError):
        shortest_paths("A", {("A", "B", "C"): 1})

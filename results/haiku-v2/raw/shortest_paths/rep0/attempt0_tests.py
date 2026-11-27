import math

import pytest

from shortest_paths import shortest_paths


INF = math.inf


def test_spec_example_exact_values():
    graph = {
        ('A', 'B'): 3,
        ('A', 'C'): 3,
        ('A', 'F'): 5,
        ('C', 'B'): -2,
        ('C', 'D'): 7,
        ('C', 'E'): 4,
        ('D', 'E'): -5,
        ('E', 'F'): -1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4}


def test_spec_example_key_set_matches_nodes():
    graph = {
        ('A', 'B'): 3,
        ('A', 'C'): 3,
        ('A', 'F'): 5,
        ('C', 'B'): -2,
        ('C', 'D'): 7,
        ('C', 'E'): 4,
        ('D', 'E'): -5,
        ('E', 'F'): -1,
    }
    assert set(shortest_paths('A', graph).keys()) == {'A', 'B', 'C', 'D', 'E', 'F'}


def test_returns_dict():
    assert isinstance(shortest_paths('A', {('A', 'B'): 1}), dict)


def test_source_with_no_edges_maps_to_zero():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_edge_positive_weight():
    assert shortest_paths('A', {('A', 'B'): 5}) == {'A': 0, 'B': 5}


def test_single_edge_negative_weight():
    assert shortest_paths('A', {('A', 'B'): -3}) == {'A': 0, 'B': -3}


def test_single_edge_zero_weight():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_all_zero_weights():
    graph = {('A', 'B'): 0, ('B', 'C'): 0, ('C', 'D'): 0}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0, 'C': 0, 'D': 0}


def test_chooses_lower_total_weight_over_fewer_hops():
    graph = {
        ('A', 'B'): 10,
        ('A', 'C'): 1,
        ('C', 'D'): 1,
        ('D', 'B'): 1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 3, 'C': 1, 'D': 2}


def test_negative_edge_shortcut_is_used():
    graph = {
        ('A', 'B'): 4,
        ('A', 'C'): 2,
        ('C', 'B'): -5,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': -3, 'C': 2}


def test_negative_edge_back_into_source_does_not_lower_source():
    graph = {
        ('A', 'B'): 2,
        ('B', 'A'): -1,
    }
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert result['B'] == 2


def test_cycle_with_positive_total_weight():
    graph = {
        ('A', 'B'): 1,
        ('B', 'A'): 1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1}


def test_positive_self_loop_on_source_keeps_zero():
    assert shortest_paths('A', {('A', 'A'): 5, ('A', 'B'): 2}) == {'A': 0, 'B': 2}


def test_zero_self_loop_on_source_keeps_zero():
    assert shortest_paths('A', {('A', 'A'): 0, ('A', 'B'): 2}) == {'A': 0, 'B': 2}


def test_unreachable_node_is_infinite():
    graph = {
        ('A', 'B'): 1,
        ('X', 'Y'): 1,
        ('Y', 'X'): 1,
    }
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert result['B'] == 1
    assert result['X'] == INF
    assert result['Y'] == INF


def test_unreachable_negative_cycle_free_region_not_negative():
    graph = {
        ('A', 'B'): 1,
        ('X', 'Y'): -5,
        ('Y', 'X'): 2,
    }
    result = shortest_paths('A', graph)
    assert result['X'] == INF
    assert result['Y'] == INF


def test_source_is_not_a_destination_still_zero():
    graph = {
        ('A', 'B'): 1,
        ('B', 'C'): 1,
    }
    assert shortest_paths('A', graph)['A'] == 0


def test_chain_listed_in_reverse_order_needs_multiple_passes():
    graph = {
        ('D', 'E'): 1,
        ('C', 'D'): 1,
        ('B', 'C'): 1,
        ('A', 'B'): 1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}


def test_long_chain_listed_in_reverse_order():
    n = 150
    nodes = list(range(n))
    graph = {(nodes[i], nodes[i + 1]): 1 for i in range(n - 1)}
    reversed_graph = dict(reversed(list(graph.items())))
    result = shortest_paths(0, reversed_graph)
    assert result == {i: i for i in range(n)}


def test_long_chain_with_negative_weights_exact():
    n = 100
    graph = {(i, i + 1): -1 for i in range(n)}
    reversed_graph = dict(reversed(list(graph.items())))
    result = shortest_paths(0, reversed_graph)
    assert result[n] == -n
    assert result[1] == -1
    assert result[0] == 0


@pytest.mark.parametrize(
    "weight_a, weight_b, expected",
    [
        (0.5, 0.25, 0.75),
        (-0.5, 0.25, -0.25),
        (1.5, -2.0, -0.5),
    ],
)
def test_float_weights(weight_a, weight_b, expected):
    graph = {('A', 'B'): weight_a, ('B', 'C'): weight_b}
    assert shortest_paths('A', graph)['C'] == expected


@pytest.mark.parametrize(
    "source, edges, expected",
    [
        (1, {(1, 2): 1, (2, 3): 1}, {1: 0, 2: 1, 3: 2}),
        (0, {(0, 1): -1, (1, 2): -1}, {0: 0, 1: -1, 2: -2}),
    ],
)
def test_integer_node_ids(source, edges, expected):
    assert shortest_paths(source, edges) == expected


def test_tuple_node_ids():
    graph = {
        ((0, 0), (0, 1)): 2,
        ((0, 1), (1, 1)): 3,
        ((0, 0), (1, 1)): 10,
    }
    result = shortest_paths((0, 0), graph)
    assert result == {(0, 0): 0, (0, 1): 2, (1, 1): 5}


def test_parallel_paths_with_equal_weight_tie():
    graph = {
        ('A', 'B'): 2,
        ('A', 'C'): 1,
        ('C', 'B'): 1,
    }
    assert shortest_paths('A', graph)['B'] == 2


def test_input_graph_not_mutated():
    graph = {
        ('A', 'B'): 3,
        ('B', 'C'): -1,
    }
    snapshot = dict(graph)
    shortest_paths('A', graph)
    assert graph == snapshot


def test_repeated_calls_are_deterministic():
    graph = {
        ('A', 'B'): 3,
        ('A', 'C'): 3,
        ('C', 'B'): -2,
        ('B', 'D'): 1,
    }
    first = shortest_paths('A', graph)
    second = shortest_paths('A', graph)
    assert first == second == {'A': 0, 'B': 1, 'C': 3, 'D': 2}


def test_none_graph_raises_type_error():
    with pytest.raises(TypeError):
        shortest_paths('A', None)


def test_non_numeric_weight_raises_type_error():
    with pytest.raises(TypeError):
        shortest_paths('A', {('A', 'B'): 'heavy'})

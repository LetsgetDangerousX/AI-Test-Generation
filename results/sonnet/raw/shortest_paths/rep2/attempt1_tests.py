import pytest
from shortest_paths import shortest_paths

INF = float('inf')


def test_spec_example():
    g = {
        ('A', 'B'): 3,
        ('A', 'C'): 3,
        ('A', 'F'): 5,
        ('C', 'B'): -2,
        ('C', 'D'): 7,
        ('C', 'E'): 4,
        ('D', 'E'): -5,
        ('E', 'F'): -1,
    }
    assert shortest_paths('A', g) == {'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4}


def test_empty_graph():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_edge():
    assert shortest_paths('A', {('A', 'B'): 5}) == {'A': 0, 'B': 5}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -5}) == {'A': 0, 'B': -5}


def test_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_chain_in_reverse_edge_order_needs_all_passes():
    g = {('C', 'D'): 1, ('B', 'C'): 1, ('A', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 2, 'D': 3}


def test_longer_reverse_chain():
    g = {}
    nodes = list(range(8))
    for i in reversed(range(7)):
        g[(nodes[i], nodes[i + 1])] = 2
    assert shortest_paths(0, g) == {i: 2 * i for i in range(8)}


def test_negative_chain():
    g = {('B', 'C'): -1, ('A', 'B'): -1}
    assert shortest_paths('A', g) == {'A': 0, 'B': -1, 'C': -2}


def test_unreachable_nodes_are_infinite():
    g = {('X', 'Y'): 1, ('Y', 'X'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'X': INF, 'Y': INF}


def test_unreachable_with_negative_edge_stays_infinite():
    g = {('X', 'Y'): -3, ('Y', 'X'): 3, ('A', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'X': INF, 'Y': INF}


def test_prefers_cheaper_longer_path():
    g = {('A', 'C'): 10, ('A', 'B'): 1, ('B', 'C'): 2}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 3}


def test_prefers_direct_edge_when_cheaper():
    g = {('A', 'C'): 2, ('A', 'B'): 1, ('B', 'C'): 5}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 2}


def test_negative_edge_beats_direct():
    g = {('A', 'B'): 4, ('A', 'C'): 5, ('C', 'B'): -3}
    assert shortest_paths('A', g) == {'A': 0, 'B': 2, 'C': 5}


def test_self_loop_positive_ignored():
    g = {('A', 'A'): 3, ('A', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1}


def test_zero_weight_cycle_back_to_source():
    g = {('A', 'B'): 1, ('B', 'A'): -1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1}


def test_positive_cycle_not_exploited():
    g = {('A', 'B'): 1, ('B', 'C'): 1, ('C', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 2}


def test_float_weights():
    g = {('A', 'B'): 0.5, ('B', 'C'): 1.25}
    assert shortest_paths('A', g) == {'A': 0, 'B': 0.5, 'C': 1.75}


def test_integer_node_ids():
    g = {(1, 2): 4, (2, 3): -1, (1, 3): 10}
    assert shortest_paths(1, g) == {1: 0, 2: 4, 3: 3}


def test_source_in_cycle():
    res = shortest_paths('B', {('B', 'C'): 1, ('C', 'D'): 1, ('D', 'B'): 5})
    assert res == {'B': 0, 'C': 1, 'D': 2}


def test_source_in_middle_of_cycle_graph():
    g = {('B', 'C'): 1, ('C', 'D'): 1, ('D', 'B'): 5}
    assert shortest_paths('C', g) == {'B': 6, 'C': 0, 'D': 1}


def test_diamond_with_negative():
    g = {
        ('A', 'B'): 2,
        ('A', 'C'): 4,
        ('B', 'D'): 7,
        ('C', 'D'): -3,
        ('D', 'E'): 1,
    }
    assert shortest_paths('A', g) == {'A': 0, 'B': 2, 'C': 4, 'D': 1, 'E': 2}


def test_input_not_mutated():
    g = {('A', 'B'): 1}
    shortest_paths('A', g)
    assert g == {('A', 'B'): 1}

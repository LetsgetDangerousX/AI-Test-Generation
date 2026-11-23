import pytest
from shortest_paths import shortest_paths

INF = float('inf')


def test_spec_example():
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


def test_empty_graph():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_edge():
    assert shortest_paths('A', {('A', 'B'): 4}) == {'A': 0, 'B': 4}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -4}) == {'A': 0, 'B': -4}


def test_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_chain_in_forward_order():
    g = {('A', 'B'): 1, ('B', 'C'): 2, ('C', 'D'): 3}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 3, 'D': 6}


def test_chain_in_reverse_order_needs_all_passes():
    g = {('C', 'D'): 3, ('B', 'C'): 2, ('A', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 3, 'D': 6}


def test_negative_chain_reverse_order():
    g = {('D', 'E'): -4, ('C', 'D'): -3, ('B', 'C'): -2, ('A', 'B'): -1}
    assert shortest_paths('A', g) == {'A': 0, 'B': -1, 'C': -3, 'D': -6, 'E': -10}


def test_negative_edge_beats_direct():
    g = {('A', 'B'): 5, ('A', 'C'): 2, ('C', 'B'): -4}
    assert shortest_paths('A', g) == {'A': 0, 'B': -2, 'C': 2}


def test_direct_beats_longer_path():
    g = {('A', 'B'): 1, ('A', 'C'): 10, ('B', 'C'): 10}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 10}


def test_unreachable_nodes_are_infinite():
    g = {('A', 'B'): 1, ('C', 'D'): 2, ('D', 'C'): 3}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': INF, 'D': INF}


def test_unreachable_with_negative_edge_stays_infinite():
    g = {('A', 'B'): 1, ('C', 'D'): -2, ('D', 'C'): 3}
    r = shortest_paths('A', g)
    assert r['C'] == INF
    assert r['D'] == INF
    assert r['B'] == 1


def test_positive_cycle():
    g = {('A', 'B'): 1, ('B', 'C'): 1, ('C', 'A'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 2}


def test_source_with_incoming_edge_stays_zero():
    g = {('A', 'B'): 2, ('B', 'A'): -1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 2}


def test_self_loop_positive_on_source():
    g = {('A', 'A'): 1, ('A', 'B'): 2}
    assert shortest_paths('A', g) == {'A': 0, 'B': 2}


def test_zero_weight_cycle():
    g = {('A', 'B'): 1, ('B', 'C'): -1, ('C', 'B'): 1}
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 0}


def test_float_weights():
    g = {('A', 'B'): 0.5, ('B', 'C'): 0.25}
    assert shortest_paths('A', g) == {'A': 0, 'B': 0.5, 'C': 0.75}


def test_integer_node_ids():
    g = {(1, 2): 7, (2, 3): -3, (1, 3): 10}
    assert shortest_paths(1, g) == {1: 0, 2: 7, 3: 4}


def test_diamond_with_negative_late_improvement():
    g = {
        ('D', 'E'): -10,
        ('C', 'D'): 1,
        ('B', 'C'): 1,
        ('A', 'B'): 1,
        ('A', 'E'): 5,
    }
    assert shortest_paths('A', g) == {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': -7}


def test_result_values_for_all_targets_present():
    g = {('A', 'B'): 1, ('A', 'C'): 2, ('A', 'D'): 3}
    r = shortest_paths('A', g)
    assert set(r) == {'A', 'B', 'C', 'D'}
    assert r == {'A': 0, 'B': 1, 'C': 2, 'D': 3}

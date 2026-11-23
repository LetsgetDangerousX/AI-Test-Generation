import pytest

from shortest_paths import shortest_paths

INF = float('inf')


def test_spec_example():
    edges = {
        ('A', 'B'): 3,
        ('A', 'C'): 3,
        ('A', 'F'): 5,
        ('C', 'B'): -2,
        ('C', 'D'): 7,
        ('C', 'E'): 4,
        ('D', 'E'): -5,
        ('E', 'F'): -1,
    }
    assert shortest_paths('A', edges) == {'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4}


def test_empty_graph_returns_only_source():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_edge():
    assert shortest_paths('A', {('A', 'B'): 7}) == {'A': 0, 'B': 7}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -4}) == {'A': 0, 'B': -4}


def test_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_chain_in_reverse_edge_order_needs_all_passes():
    edges = {('C', 'D'): 1, ('B', 'C'): 1, ('A', 'B'): 1}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 1, 'C': 2, 'D': 3}


def test_longer_reverse_chain():
    edges = {}
    nodes = list(range(8))
    for i in reversed(range(7)):
        edges[(i, i + 1)] = 2
    assert shortest_paths(0, edges) == {i: 2 * i for i in nodes}


def test_reverse_chain_with_negative_weights():
    edges = {('C', 'D'): -3, ('B', 'C'): 2, ('A', 'B'): -1}
    assert shortest_paths('A', edges) == {'A': 0, 'B': -1, 'C': 1, 'D': -2}


def test_unreachable_target_is_infinity():
    edges = {('A', 'B'): 1, ('C', 'D'): 1, ('D', 'C'): 1}
    res = shortest_paths('A', edges)
    assert res['A'] == 0
    assert res['B'] == 1
    assert res['C'] == INF
    assert res['D'] == INF
    assert set(res) == {'A', 'B', 'C', 'D'}


def test_prefers_cheaper_longer_path():
    edges = {('A', 'B'): 10, ('A', 'C'): 1, ('C', 'B'): 2}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 3, 'C': 1}


def test_negative_path_beats_direct_edge():
    edges = {('A', 'B'): 1, ('A', 'C'): 5, ('C', 'D'): -10, ('D', 'B'): 2}
    assert shortest_paths('A', edges) == {'A': 0, 'B': -3, 'C': 5, 'D': -5}


def test_cycle_back_to_source_keeps_source_zero():
    edges = {('A', 'B'): 1, ('B', 'A'): 1}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 1}


def test_positive_self_loop_ignored():
    edges = {('A', 'A'): 5, ('A', 'B'): 2}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 2}


def test_zero_weight_cycle():
    edges = {('A', 'B'): 1, ('B', 'C'): -1, ('C', 'B'): 1}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 1, 'C': 0}


def test_negative_edge_into_source_without_negative_cycle():
    edges = {('A', 'B'): 5, ('B', 'A'): -2}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 5}


def test_float_weights():
    edges = {('A', 'B'): 0.5, ('B', 'C'): 0.25}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 0.5, 'C': 0.75}


def test_diamond_graph():
    edges = {('A', 'B'): 1, ('A', 'C'): 4, ('B', 'D'): 5, ('C', 'D'): 1}
    assert shortest_paths('A', edges) == {'A': 0, 'B': 1, 'C': 4, 'D': 5}


def test_source_not_first_node():
    edges = {('A', 'B'): 1, ('B', 'C'): 2, ('C', 'A'): 3}
    assert shortest_paths('B', edges) == {'A': 5, 'B': 0, 'C': 2}


def test_integer_nodes():
    edges = {(1, 2): 4, (2, 3): -1, (1, 3): 10}
    assert shortest_paths(1, edges) == {1: 0, 2: 4, 3: 3}


def test_source_isolated_with_only_unreachable_cycle():
    edges = {('B', 'C'): 1, ('C', 'B'): 1}
    res = shortest_paths('A', edges)
    assert res == {'A': 0, 'B': INF, 'C': INF}


def test_does_not_mutate_input():
    edges = {('A', 'B'): 3, ('B', 'C'): -1}
    copy = dict(edges)
    shortest_paths('A', edges)
    assert edges == copy

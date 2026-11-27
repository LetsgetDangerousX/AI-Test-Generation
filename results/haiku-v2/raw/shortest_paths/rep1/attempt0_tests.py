import copy
import math

import pytest

from shortest_paths import shortest_paths


def make_reversed_chain(n, weight=1):
    """Chain N0 -> N1 -> ... -> N(n-1), edges listed in reverse order.

    With reverse listing, each pass only extends the known path by one edge,
    so convergence needs exactly n - 1 passes.
    """
    edges = [(f"N{i}", f"N{i + 1}") for i in range(n - 1)]
    edges.reverse()
    return {edge: weight for edge in edges}


def test_spec_example_exact_output():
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
    assert shortest_paths('A', graph) == {
        'A': 0, 'C': 3, 'B': 1, 'E': 5, 'D': 10, 'F': 4,
    }


def test_returns_dict():
    assert isinstance(shortest_paths('A', {('A', 'B'): 1}), dict)


def test_no_edges_returns_only_source_with_zero():
    assert shortest_paths('A', {}) == {'A': 0}


def test_single_positive_edge():
    assert shortest_paths('A', {('A', 'B'): 5}) == {'A': 0, 'B': 5}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -3}) == {'A': 0, 'B': -3}


def test_single_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_zero_weight_cycle_is_allowed():
    result = shortest_paths('A', {('A', 'B'): 0, ('B', 'A'): 0})
    assert result == {'A': 0, 'B': 0}


def test_source_self_loop_positive_stays_zero():
    assert shortest_paths('A', {('A', 'A'): 2}) == {'A': 0}


def test_source_self_loop_zero_stays_zero():
    assert shortest_paths('A', {('A', 'A'): 0}) == {'A': 0}


def test_source_with_incoming_edge_remains_zero():
    # Cycle A->B->A has total weight 1 (non-negative), so it is valid.
    graph = {('B', 'A'): -5, ('A', 'B'): 6}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 6}


def test_negative_edge_beats_direct_positive_edge():
    graph = {('A', 'B'): 4, ('A', 'C'): 2, ('C', 'B'): -5}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -3, 'C': 2}


def test_parallel_paths_choose_minimum():
    graph = {('A', 'B'): 1, ('A', 'C'): 1, ('B', 'D'): 5, ('C', 'D'): 2}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': 1, 'D': 3}


def test_path_with_multiple_negative_edges():
    graph = {('A', 'B'): 1, ('B', 'C'): -2, ('C', 'D'): -3}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': -1, 'D': -4}


def test_all_negative_chain():
    graph = {('A', 'B'): -1, ('B', 'C'): -1, ('C', 'D'): -1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -1, 'C': -2, 'D': -3}


@pytest.mark.parametrize("n", [2, 3, 4, 5, 10])
def test_reversed_chain_requires_all_passes(n):
    graph = make_reversed_chain(n)
    expected = {f"N{i}": i for i in range(n)}
    assert shortest_paths("N0", graph) == expected


def test_long_reversed_chain_200_nodes():
    n = 200
    graph = make_reversed_chain(n)
    result = shortest_paths("N0", graph)
    assert len(result) == n
    assert result == {f"N{i}": i for i in range(n)}


def test_reversed_chain_with_negative_weights():
    graph = {('C', 'D'): -2, ('B', 'C'): -2, ('A', 'B'): -2}
    assert shortest_paths('A', graph) == {'A': 0, 'B': -2, 'C': -4, 'D': -6}


def test_unreachable_cycle_is_infinite():
    graph = {('X', 'Y'): 1, ('Y', 'X'): 1}
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert math.isinf(result['X']) and result['X'] > 0
    assert math.isinf(result['Y']) and result['Y'] > 0
    assert set(result) == {'A', 'X', 'Y'}


def test_unreachable_component_alongside_reachable_one():
    graph = {('A', 'B'): 2, ('X', 'Y'): 1, ('Y', 'X'): 1}
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert result['B'] == 2
    assert math.isinf(result['X']) and result['X'] > 0
    assert math.isinf(result['Y']) and result['Y'] > 0


def test_source_absent_from_graph_gets_zero():
    graph = {('X', 'Y'): 4, ('Y', 'X'): 1}
    result = shortest_paths('Q', graph)
    assert result['Q'] == 0
    assert result['X'] == math.inf
    assert result['Y'] == math.inf


def test_integer_node_ids():
    graph = {(1, 2): 3, (2, 3): -1, (1, 3): 5}
    assert shortest_paths(1, graph) == {1: 0, 2: 3, 3: 2}


def test_float_weights_exact():
    graph = {('A', 'B'): 0.5, ('B', 'C'): 0.25}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0.5, 'C': 0.75}


def test_float_negative_weights_exact():
    graph = {('A', 'B'): 1.5, ('B', 'C'): -0.5}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1.5, 'C': 1.0}


def test_input_graph_not_mutated():
    graph = {('A', 'B'): 3, ('B', 'C'): -1, ('A', 'C'): 5}
    original = copy.deepcopy(graph)
    shortest_paths('A', graph)
    assert graph == original


def test_result_keys_are_exactly_source_and_edge_heads():
    graph = {('A', 'B'): 1, ('B', 'C'): 1, ('C', 'D'): 1}
    result = shortest_paths('A', graph)
    assert set(result) == {'A', 'B', 'C', 'D'}


def test_zero_weight_path_versus_direct_edge():
    graph = {('A', 'B'): 0, ('B', 'C'): 0, ('A', 'C'): 1}
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0, 'C': 0}


@pytest.mark.parametrize(
    "source, expected",
    [
        ('A', {'A': 0, 'B': 1}),
        ('B', {'B': 0, 'A': 2}),
    ],
)
def test_result_depends_on_source(source, expected):
    graph = {('A', 'B'): 1, ('B', 'A'): 2}
    assert shortest_paths(source, graph) == expected

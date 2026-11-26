import copy
import math
from itertools import permutations

import pytest

from shortest_paths import shortest_paths


INF = float('inf')


def reversed_chain(n, weight):
    """Chain 0 -> 1 -> ... -> n-1 whose edges are inserted in reverse order.

    With reversed insertion order, each relaxation pass only propagates
    one hop, so the far end of the chain needs exactly n - 1 passes.
    """
    edges = [((i, i + 1), weight) for i in range(n - 1)]
    edges.reverse()
    return dict(edges)


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_exact_result():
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


def test_spec_example_has_exactly_the_graph_nodes():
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
    result = shortest_paths('A', graph)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'A', 'B', 'C', 'D', 'E', 'F'}


# ---------------------------------------------------------------------------
# Basic and edge cases
# ---------------------------------------------------------------------------

def test_single_edge():
    assert shortest_paths('A', {('A', 'B'): 5}) == {'A': 0, 'B': 5}


def test_single_negative_edge():
    assert shortest_paths('A', {('A', 'B'): -5}) == {'A': 0, 'B': -5}


def test_zero_weight_edge():
    assert shortest_paths('A', {('A', 'B'): 0}) == {'A': 0, 'B': 0}


def test_empty_graph_returns_only_source():
    assert shortest_paths('A', {}) == {'A': 0}


@pytest.mark.parametrize('source', ['A', 0, 'Z'])
def test_empty_graph_returns_only_source_for_any_source(source):
    assert shortest_paths(source, {}) == {source: 0}


def test_zero_weight_self_loop_keeps_source_at_zero():
    assert shortest_paths('A', {('A', 'A'): 0}) == {'A': 0}


def test_positive_self_loop_does_not_change_source():
    assert shortest_paths('A', {('A', 'A'): 7}) == {'A': 0}


def test_source_is_zero_even_when_it_is_only_a_tail():
    result = shortest_paths('A', {('A', 'B'): 2, ('B', 'C'): 3})
    assert result['A'] == 0
    assert result == {'A': 0, 'B': 2, 'C': 5}


def test_unreachable_nodes_are_infinite():
    graph = {
        ('A', 'B'): 1,
        ('C', 'D'): 1,
        ('D', 'C'): 1,
    }
    result = shortest_paths('A', graph)
    assert result['A'] == 0
    assert result['B'] == 1
    assert math.isinf(result['C']) and result['C'] > 0
    assert math.isinf(result['D']) and result['D'] > 0
    assert set(result.keys()) == {'A', 'B', 'C', 'D'}


def test_unreachable_node_with_only_incoming_edge_from_unreachable_part():
    graph = {
        ('A', 'B'): 1,
        ('X', 'Y'): -4,
        ('Y', 'X'): 2,
    }
    result = shortest_paths('A', graph)
    assert result['B'] == 1
    assert math.isinf(result['X']) and math.isinf(result['Y'])


# ---------------------------------------------------------------------------
# Shortest-path selection
# ---------------------------------------------------------------------------

def test_shorter_indirect_path_is_chosen_over_longer_direct_edge():
    graph = {
        ('A', 'B'): 4,
        ('A', 'C'): 1,
        ('C', 'B'): 2,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 3, 'C': 1}


def test_direct_edge_chosen_when_cheaper_than_indirect():
    graph = {
        ('A', 'B'): 1,
        ('A', 'C'): 2,
        ('C', 'B'): 5,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': 2}


def test_negative_edge_beats_direct_positive_edge():
    graph = {
        ('A', 'B'): 4,
        ('A', 'C'): 1,
        ('C', 'B'): -5,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': -4, 'C': 1}


def test_negative_chain_accumulates():
    graph = {
        ('A', 'B'): -1,
        ('B', 'C'): -2,
        ('C', 'D'): 3,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': -1, 'C': -3, 'D': 0}


def test_negative_edges_into_already_settled_node_are_used():
    graph = {
        ('A', 'B'): 10,
        ('A', 'C'): 2,
        ('C', 'D'): 1,
        ('D', 'B'): -9,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': -6, 'C': 2, 'D': 3}


def test_zero_weight_edges_on_path():
    graph = {
        ('A', 'B'): 0,
        ('B', 'C'): 0,
        ('C', 'D'): 2,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0, 'C': 0, 'D': 2}


def test_float_weights_are_exact():
    graph = {
        ('A', 'B'): 0.5,
        ('B', 'C'): -0.25,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 0.5, 'C': 0.25}


# ---------------------------------------------------------------------------
# Cycles
# ---------------------------------------------------------------------------

def test_positive_cycle_through_source_keeps_source_at_zero():
    graph = {
        ('A', 'B'): 1,
        ('B', 'C'): 1,
        ('C', 'A'): 1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': 2}


def test_zero_weight_cycle_is_allowed():
    graph = {
        ('A', 'B'): 2,
        ('B', 'C'): 0,
        ('C', 'B'): 0,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 2, 'C': 2}


def test_negative_edge_inside_non_negative_cycle():
    graph = {
        ('A', 'B'): 1,
        ('B', 'C'): -3,
        ('C', 'B'): 3,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': -2}


# ---------------------------------------------------------------------------
# Pass count / convergence boundaries
# ---------------------------------------------------------------------------

def test_longest_shortest_path_requires_all_passes():
    # Shortest path A->B->C->D has 3 edges and the edges are inserted in
    # reverse order, so the final node is only settled on the last pass.
    graph = {
        ('C', 'D'): 1,
        ('B', 'C'): 1,
        ('A', 'B'): 1,
    }
    assert shortest_paths('A', graph) == {'A': 0, 'B': 1, 'C': 2, 'D': 3}


@pytest.mark.parametrize('n', [2, 3, 4, 5, 10, 100])
def test_reversed_unit_chain_positive(n):
    result = shortest_paths(0, reversed_chain(n, 1))
    assert result == {i: i for i in range(n)}


@pytest.mark.parametrize('n', [2, 3, 4, 5, 10, 100])
def test_reversed_unit_chain_negative(n):
    result = shortest_paths(0, reversed_chain(n, -1))
    assert result == {i: -i for i in range(n)}


# ---------------------------------------------------------------------------
# Order independence and input handling
# ---------------------------------------------------------------------------

SMALL_GRAPH_EDGES = [
    (('A', 'B'), 4),
    (('A', 'C'), 1),
    (('C', 'B'), -2),
    (('B', 'D'), 3),
    (('C', 'D'), 5),
]
SMALL_GRAPH_EXPECTED = {'A': 0, 'B': -1, 'C': 1, 'D': 2}


@pytest.mark.parametrize('ordering', list(permutations(SMALL_GRAPH_EDGES)))
def test_result_is_independent_of_edge_insertion_order(ordering):
    graph = dict(ordering)
    assert shortest_paths('A', graph) == SMALL_GRAPH_EXPECTED


def test_input_graph_is_not_mutated():
    graph = {
        ('A', 'B'): 3,
        ('B', 'C'): -2,
        ('A', 'C'): 5,
    }
    snapshot = copy.deepcopy(graph)
    shortest_paths('A', graph)
    assert graph == snapshot


def test_repeated_calls_are_independent():
    # Every node appears as a head of some edge, so any source is valid.
    graph = {
        ('A', 'B'): 2,
        ('B', 'C'): -1,
        ('C', 'A'): 4,
    }
    first = shortest_paths('A', graph)
    second = shortest_paths('B', graph)
    assert first == {'A': 0, 'B': 2, 'C': 1}
    assert second == {'A': 3, 'B': 0, 'C': -1}

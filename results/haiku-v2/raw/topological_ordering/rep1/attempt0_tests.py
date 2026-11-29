import itertools
import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make_graph(names, edges):
    """Build Node objects with explicit (non-shared) edge lists.

    Node's default arguments are mutable lists shared between instances,
    so every node gets its own incoming_nodes/outgoing_nodes lists here.
    """
    nodes = {
        name: Node(value=name, incoming_nodes=[], outgoing_nodes=[])
        for name in names
    }
    for src, dst in edges:
        nodes[src].outgoing_nodes.append(nodes[dst])
        nodes[dst].incoming_nodes.append(nodes[src])
    return [nodes[name] for name in names]


def values(result):
    return [n.value for n in result]


def assert_respects_edges(result, edges):
    positions = {n.value: i for i, n in enumerate(result)}
    for src, dst in edges:
        assert positions[src] < positions[dst], f"{src} must precede {dst}"


# ---------------------------------------------------------------------------
# Normal and edge cases
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert topological_ordering([]) == []


def test_single_isolated_node_is_returned():
    nodes = make_graph(["a"], [])
    result = topological_ordering(nodes)
    assert len(result) == 1
    assert result[0] is nodes[0]


def test_isolated_nodes_keep_input_order():
    nodes = make_graph(["c", "a", "b"], [])
    assert values(topological_ordering(nodes)) == ["c", "a", "b"]


def test_chain_in_forward_input_order():
    nodes = make_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


def test_chain_in_reversed_input_order():
    nodes = make_graph(["c", "b", "a"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


@pytest.mark.parametrize("perm", list(itertools.permutations(["a", "b", "c", "d"])))
def test_chain_has_unique_order_for_every_input_permutation(perm):
    edges = [("a", "b"), ("b", "c"), ("c", "d")]
    nodes = make_graph(list(perm), edges)
    assert values(topological_ordering(nodes)) == ["a", "b", "c", "d"]


def test_diamond_exact_order():
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
    nodes = make_graph(["D", "C", "B", "A"], edges)
    result = topological_ordering(nodes)
    assert values(result) == ["A", "B", "C", "D"]


def test_node_appears_once_when_reached_from_many_predecessors():
    edges = [("A", "D"), ("B", "D"), ("C", "D")]
    nodes = make_graph(["A", "B", "C", "D"], edges)
    result = topological_ordering(nodes)
    assert values(result) == ["A", "B", "C", "D"]
    assert len(result) == 4


def test_node_waits_until_all_predecessors_are_placed():
    # X needs R1 and Y; Y only becomes available after R2 is placed.
    edges = [("R1", "X"), ("Y", "X"), ("R2", "Y")]
    nodes = make_graph(["X", "Y", "R1", "R2"], edges)
    result = topological_ordering(nodes)
    assert values(result) == ["R1", "R2", "Y", "X"]


def test_fan_in_from_two_roots_places_join_last():
    nodes = make_graph(["C", "B", "A"], [("A", "C"), ("B", "C")])
    assert values(topological_ordering(nodes)) == ["B", "A", "C"]


def test_disconnected_components_are_each_ordered():
    edges = [("a", "b"), ("c", "d")]
    nodes = make_graph(["d", "c", "b", "a"], edges)
    assert values(topological_ordering(nodes)) == ["c", "a", "d", "b"]


def test_mixed_roots_and_deep_dependency():
    edges = [("s", "m"), ("t", "m"), ("m", "e")]
    nodes = make_graph(["e", "m", "t", "s"], edges)
    assert values(topological_ordering(nodes)) == ["t", "s", "m", "e"]


def test_long_chain_in_reversed_order():
    names = [f"n{i}" for i in range(200)]
    edges = [(names[i], names[i + 1]) for i in range(199)]
    nodes = make_graph(list(reversed(names)), edges)
    assert values(topological_ordering(nodes)) == names


# ---------------------------------------------------------------------------
# Structural properties
# ---------------------------------------------------------------------------

def test_result_contains_the_same_node_objects():
    nodes = make_graph(["a", "b"], [("a", "b")])
    result = topological_ordering(nodes)
    assert len(result) == len(nodes)
    for r in result:
        assert any(r is n for n in nodes)


def test_result_is_a_new_list_object():
    nodes = make_graph(["a", "b"], [("a", "b")])
    result = topological_ordering(nodes)
    assert result is not nodes


def test_input_list_is_not_mutated():
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
    nodes = make_graph(["D", "C", "B", "A"], edges)
    before_nodes = list(nodes)
    before_incoming = {n.value: list(n.incoming_nodes) for n in nodes}
    before_outgoing = {n.value: list(n.outgoing_nodes) for n in nodes}

    topological_ordering(nodes)

    assert nodes == before_nodes
    for n in nodes:
        assert list(n.incoming_nodes) == before_incoming[n.value]
        assert list(n.outgoing_nodes) == before_outgoing[n.value]


def test_tuple_input_gives_same_result_as_list_input():
    edges = [("a", "c"), ("b", "c")]
    nodes_list = make_graph(["c", "b", "a"], edges)
    nodes_tuple = tuple(nodes_list)
    assert values(topological_ordering(nodes_tuple)) == values(
        topological_ordering(nodes_list)
    )


# ---------------------------------------------------------------------------
# Randomized property checks (fixed seed)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", [1, 7, 42, 20240601])
def test_random_dag_is_fully_and_validly_ordered(seed):
    rng = random.Random(seed)
    n = 30
    names = [f"n{i}" for i in range(n)]
    # Only forward edges (i < j) guarantee acyclicity.
    edges = [
        (names[i], names[j])
        for i in range(n)
        for j in range(i + 1, n)
        if rng.random() < 0.15
    ]
    order = list(names)
    rng.shuffle(order)
    nodes = make_graph(order, edges)

    result = topological_ordering(nodes)

    assert len(result) == n
    assert sorted(values(result)) == sorted(names)
    assert len({id(r) for r in result}) == n
    assert_respects_edges(result, edges)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [None, 5, 3.14])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        topological_ordering(bad_input)

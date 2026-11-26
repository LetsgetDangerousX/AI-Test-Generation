import itertools
import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def build_graph(names, edges):
    """Build Node objects with fresh lists (avoids Node's shared mutable defaults).

    Returns (nodes_in_names_order, lookup_by_name). Edges are wired in the
    order given, so outgoing/incoming list order is deterministic.
    """
    by_name = {
        name: Node(
            value=name,
            successor=None,
            successors=[],
            predecessors=[],
            incoming_nodes=[],
            outgoing_nodes=[],
        )
        for name in names
    }
    for src, dst in edges:
        by_name[src].outgoing_nodes.append(by_name[dst])
        by_name[dst].incoming_nodes.append(by_name[src])
    return [by_name[name] for name in names], by_name


def values(result):
    return [n.value for n in result]


def assert_valid_topological(result, expected_names, edges):
    """Order-independent check: every name appears exactly once and every
    edge (u, v) has u placed before v."""
    result_values = values(result)
    assert len(result_values) == len(expected_names)
    assert sorted(result_values, key=repr) == sorted(expected_names, key=repr)
    position = {v: i for i, v in enumerate(result_values)}
    for u, v in edges:
        assert position[u] < position[v], f"edge {u}->{v} violated in {result_values}"


# ---------------------------------------------------------------------------
# Basic and edge cases
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert topological_ordering([]) == []


def test_single_isolated_node_is_returned():
    nodes, _ = build_graph(["only"], [])
    assert values(topological_ordering(nodes)) == ["only"]


def test_isolated_nodes_keep_input_order():
    nodes, _ = build_graph(["x", "y", "z"], [])
    assert values(topological_ordering(nodes)) == ["x", "y", "z"]


def test_isolated_nodes_reversed_input_order_preserved():
    nodes, _ = build_graph(["x", "y", "z"], [])
    reversed_input = list(reversed(nodes))
    assert values(topological_ordering(reversed_input)) == ["z", "y", "x"]


def test_chain_in_forward_input_order():
    nodes, _ = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


def test_chain_in_reversed_input_order():
    nodes, _ = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(list(reversed(nodes)))) == ["a", "b", "c"]


def test_two_node_edge():
    nodes, _ = build_graph(["p", "q"], [("p", "q")])
    assert values(topological_ordering(nodes)) == ["p", "q"]


def test_two_node_edge_reversed_input():
    nodes, _ = build_graph(["p", "q"], [("p", "q")])
    assert values(topological_ordering([nodes[1], nodes[0]])) == ["p", "q"]


def test_diamond_exact_order():
    edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]
    nodes, _ = build_graph(["a", "b", "c", "d"], edges)
    assert values(topological_ordering(nodes)) == ["a", "b", "c", "d"]


@pytest.mark.parametrize("perm", list(itertools.permutations(["a", "b", "c", "d"])))
def test_diamond_all_input_permutations_give_same_order(perm):
    edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]
    nodes, by_name = build_graph(["a", "b", "c", "d"], edges)
    shuffled = [by_name[name] for name in perm]
    assert values(topological_ordering(shuffled)) == ["a", "b", "c", "d"]


def test_join_waits_for_all_predecessors_exact():
    # c has two predecessors a and b; it must come after both.
    nodes, _ = build_graph(["a", "b", "c"], [("a", "c"), ("b", "c")])
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


def test_join_with_reversed_input_exact():
    nodes, by_name = build_graph(["a", "b", "c"], [("a", "c"), ("b", "c")])
    result = topological_ordering([by_name["c"], by_name["b"], by_name["a"]])
    assert values(result) == ["b", "a", "c"]


def test_join_where_last_predecessor_is_added_late():
    # c depends on a (root) and b (added during traversal).
    edges = [("a", "b"), ("a", "c"), ("b", "c")]
    nodes, _ = build_graph(["a", "b", "c"], edges)
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


def test_fan_out_children_in_edge_order():
    children = [f"c{i}" for i in range(50)]
    edges = [("r", c) for c in children]
    nodes, _ = build_graph(["r"] + children, edges)
    assert values(topological_ordering(nodes)) == ["r"] + children


def test_fan_in_sink_placed_after_all_roots():
    roots = [f"r{i}" for i in range(50)]
    edges = [(r, "sink") for r in roots]
    nodes, _ = build_graph(roots + ["sink"], edges)
    assert values(topological_ordering(nodes)) == roots + ["sink"]


def test_long_chain_no_duplicates_or_drops():
    n = 200
    edges = [(i, i + 1) for i in range(n - 1)]
    nodes, _ = build_graph(list(range(n)), edges)
    assert values(topological_ordering(nodes)) == list(range(n))


def test_long_chain_reversed_input():
    n = 200
    edges = [(i, i + 1) for i in range(n - 1)]
    nodes, _ = build_graph(list(range(n)), edges)
    assert values(topological_ordering(list(reversed(nodes)))) == list(range(n))


# ---------------------------------------------------------------------------
# Contract: input handling and output identity
# ---------------------------------------------------------------------------

def test_input_list_not_mutated():
    nodes, _ = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    snapshot = list(nodes)
    topological_ordering(nodes)
    assert nodes == snapshot
    assert values(nodes) == ["a", "b", "c"]


def test_returns_new_list_object():
    nodes, _ = build_graph(["a", "b"], [("a", "b")])
    result = topological_ordering(nodes)
    assert result is not nodes


def test_repeated_calls_are_deterministic():
    edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]
    nodes, _ = build_graph(["a", "b", "c", "d"], edges)
    first = values(topological_ordering(nodes))
    second = values(topological_ordering(nodes))
    assert first == second == ["a", "b", "c", "d"]


def test_tuple_input_accepted():
    nodes, _ = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(tuple(nodes))) == ["a", "b", "c"]


def test_generator_input_accepted():
    nodes, _ = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering(n for n in nodes)) == ["a", "b", "c"]


@pytest.mark.parametrize("bad", [None, 5, 3.14])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        topological_ordering(bad)


# ---------------------------------------------------------------------------
# Randomized DAGs (fixed seeds, order-independent validity checks)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", list(range(10)))
def test_random_dag_is_valid_topological_order(seed):
    rng = random.Random(seed)
    n = 25
    names = list(range(n))
    # Edges only from lower to higher index guarantee acyclicity.
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.15]
    nodes, _ = build_graph(names, edges)
    rng.shuffle(nodes)  # randomize input order with fixed seed

    result = topological_ordering(nodes)

    assert_valid_topological(result, names, edges)


@pytest.mark.parametrize("seed", [100, 101, 102])
def test_random_dense_dag_is_valid_topological_order(seed):
    rng = random.Random(seed)
    n = 30
    names = list(range(n))
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.5]
    nodes, _ = build_graph(names, edges)
    rng.shuffle(nodes)

    result = topological_ordering(nodes)

    assert_valid_topological(result, names, edges)

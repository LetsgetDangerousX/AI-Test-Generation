import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def new_node(value):
    # Always pass fresh lists: Node's default arguments are shared mutable lists.
    return Node(
        value=value,
        successor=None,
        successors=[],
        predecessors=[],
        incoming_nodes=[],
        outgoing_nodes=[],
    )


def connect(src, dst):
    src.outgoing_nodes.append(dst)
    dst.incoming_nodes.append(src)


def values(result):
    return [n.value for n in result]


def assert_respects_edges(ordered, edge_sources):
    position = {n.value: i for i, n in enumerate(ordered)}
    for src in edge_sources:
        for dst in src.outgoing_nodes:
            assert position[src.value] < position[dst.value], (
                f"{src.value} must come before {dst.value}"
            )


# ---------- normal and exact-order cases ----------

def test_empty_input_returns_empty():
    assert list(topological_ordering([])) == []


def test_single_isolated_node():
    a = new_node("a")
    assert values(topological_ordering([a])) == ["a"]


def test_isolated_nodes_keep_input_order():
    x, y, z = new_node("x"), new_node("y"), new_node("z")
    assert values(topological_ordering([x, y, z])) == ["x", "y", "z"]


def test_isolated_nodes_reversed_input_order_preserved():
    x, y = new_node("x"), new_node("y")
    assert values(topological_ordering([y, x])) == ["y", "x"]


def test_two_node_edge():
    a, b = new_node("a"), new_node("b")
    connect(a, b)
    assert values(topological_ordering([a, b])) == ["a", "b"]
    assert values(topological_ordering([b, a])) == ["a", "b"]


def test_chain_forward_input():
    a, b, c = new_node("a"), new_node("b"), new_node("c")
    connect(a, b)
    connect(b, c)
    assert values(topological_ordering([a, b, c])) == ["a", "b", "c"]


def test_chain_reversed_input():
    a, b, c = new_node("a"), new_node("b"), new_node("c")
    connect(a, b)
    connect(b, c)
    assert values(topological_ordering([c, b, a])) == ["a", "b", "c"]


def test_diamond_exact_order():
    a, b, c, d = (new_node(v) for v in "abcd")
    connect(a, b)
    connect(a, c)
    connect(b, d)
    connect(c, d)
    assert values(topological_ordering([d, c, b, a])) == ["a", "b", "c", "d"]


def test_sink_waits_for_all_predecessors_deferred_case():
    # a->c, d->c, b->d. Processing a must not emit c before d is emitted.
    a, b, c, d = (new_node(v) for v in "abcd")
    connect(a, c)
    connect(d, c)
    connect(b, d)
    assert values(topological_ordering([a, b, c, d])) == ["a", "b", "d", "c"]


def test_fan_in_sink_emitted_after_all_sources():
    sources = [new_node(f"s{i}") for i in range(4)]
    sink = new_node("t")
    for s in sources:
        connect(s, sink)
    result = topological_ordering([sink] + sources)
    assert values(result) == ["s0", "s1", "s2", "s3", "t"]


def test_fan_out_children_in_outgoing_order():
    root = new_node("r")
    children = [new_node(f"c{i}") for i in range(5)]
    for c in children:
        connect(root, c)
    assert values(topological_ordering([root] + children)) == [
        "r", "c0", "c1", "c2", "c3", "c4",
    ]


def test_duplicate_edge_does_not_duplicate_output():
    a, b = new_node("a"), new_node("b")
    connect(a, b)
    connect(a, b)
    assert values(topological_ordering([a, b])) == ["a", "b"]


def test_tuple_input_accepted():
    a, b = new_node("a"), new_node("b")
    connect(a, b)
    assert values(topological_ordering((a, b))) == ["a", "b"]


# ---------- parametrized chains including boundary sizes ----------

@pytest.mark.parametrize("size", [1, 2, 3, 10, 200])
def test_chain_of_various_sizes_reversed_input(size):
    nodes = [new_node(i) for i in range(size)]
    for left, right in zip(nodes, nodes[1:]):
        connect(left, right)
    result = topological_ordering(list(reversed(nodes)))
    assert values(result) == list(range(size))


# ---------- output integrity ----------

def test_input_list_not_mutated():
    a, b, c = new_node("a"), new_node("b"), new_node("c")
    connect(a, b)
    connect(b, c)
    nodes = [c, b, a]
    snapshot = list(nodes)
    topological_ordering(nodes)
    assert nodes == snapshot


def test_graph_links_not_mutated():
    a, b = new_node("a"), new_node("b")
    connect(a, b)
    before_in = list(b.incoming_nodes)
    before_out = list(a.outgoing_nodes)
    topological_ordering([a, b])
    assert b.incoming_nodes == before_in
    assert a.outgoing_nodes == before_out


def test_returns_new_list_object():
    a = new_node("a")
    nodes = [a]
    result = topological_ordering(nodes)
    assert result is not nodes


def test_repeated_calls_are_deterministic():
    a, b, c, d = (new_node(v) for v in "abcd")
    connect(a, b)
    connect(a, c)
    connect(b, d)
    connect(c, d)
    nodes = [d, c, b, a]
    first = values(topological_ordering(nodes))
    second = values(topological_ordering(nodes))
    assert first == second == ["a", "b", "c", "d"]


def test_every_node_appears_exactly_once_in_diamond():
    a, b, c, d = (new_node(v) for v in "abcd")
    connect(a, b)
    connect(a, c)
    connect(b, d)
    connect(c, d)
    result = values(topological_ordering([a, b, c, d]))
    assert len(result) == 4
    assert sorted(result) == ["a", "b", "c", "d"]


def test_isolated_node_mixed_with_chain_is_included():
    a, b, lone = new_node("a"), new_node("b"), new_node("lone")
    connect(a, b)
    result = values(topological_ordering([lone, a, b]))
    assert result == ["lone", "a", "b"]


# ---------- randomized DAGs with fixed seeds ----------

@pytest.mark.parametrize("seed", [1, 7, 12345])
def test_random_dag_is_complete_and_respects_edges(seed):
    rng = random.Random(seed)
    n = 40
    nodes = [new_node(i) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.15:
                connect(nodes[i], nodes[j])
    shuffled = list(nodes)
    rng.shuffle(shuffled)

    result = topological_ordering(shuffled)

    assert len(result) == n
    assert sorted(values(result)) == list(range(n))
    assert_respects_edges(result, nodes)


# ---------- error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_ordering(None)


def test_non_node_elements_raise_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])

import pytest

from node import Node
from topological_ordering import topological_ordering


def make(*names):
    return {
        n: Node(value=n, incoming_nodes=[], outgoing_nodes=[],
                successors=[], predecessors=[])
        for n in names
    }


def edge(a, b):
    a.outgoing_nodes.append(b)
    b.incoming_nodes.append(a)


def names(result):
    return [n.value for n in result]


def assert_valid(result, nodes):
    assert len(result) == len(nodes)
    assert len({id(n) for n in result}) == len(nodes)
    assert {id(n) for n in result} == {id(n) for n in nodes}
    pos = {id(n): i for i, n in enumerate(result)}
    for n in nodes:
        for m in n.outgoing_nodes:
            assert pos[id(n)] < pos[id(m)]


def test_empty():
    assert list(topological_ordering([])) == []


def test_single_node():
    g = make("a")
    result = topological_ordering([g["a"]])
    assert len(result) == 1
    assert result[0] is g["a"]


def test_two_independent_nodes_keep_input_order():
    g = make("a", "b")
    assert names(topological_ordering([g["a"], g["b"]])) == ["a", "b"]
    assert names(topological_ordering([g["b"], g["a"]])) == ["b", "a"]


def test_simple_edge():
    g = make("a", "b")
    edge(g["a"], g["b"])
    assert names(topological_ordering([g["a"], g["b"]])) == ["a", "b"]


def test_simple_edge_reversed_input():
    g = make("a", "b")
    edge(g["a"], g["b"])
    assert names(topological_ordering([g["b"], g["a"]])) == ["a", "b"]


def test_chain_shuffled_input():
    g = make("a", "b", "c", "d")
    edge(g["a"], g["b"])
    edge(g["b"], g["c"])
    edge(g["c"], g["d"])
    result = topological_ordering([g["d"], g["b"], g["c"], g["a"]])
    assert names(result) == ["a", "b", "c", "d"]


def test_diamond():
    g = make("a", "b", "c", "d")
    edge(g["a"], g["b"])
    edge(g["a"], g["c"])
    edge(g["b"], g["d"])
    edge(g["c"], g["d"])
    result = topological_ordering([g["a"], g["b"], g["c"], g["d"]])
    assert names(result) == ["a", "b", "c", "d"]


def test_node_waits_for_all_parents():
    g = make("a", "b", "c")
    edge(g["a"], g["c"])
    edge(g["b"], g["c"])
    result = topological_ordering([g["c"], g["a"], g["b"]])
    assert names(result) == ["a", "b", "c"]


def test_multiple_roots_shared_child():
    g = make("r1", "r2", "x")
    edge(g["r1"], g["x"])
    edge(g["r2"], g["x"])
    result = topological_ordering([g["r1"], g["r2"], g["x"]])
    assert names(result) == ["r1", "r2", "x"]


def test_child_skipped_until_all_parents_placed():
    # a->b, a->d, d->b ; a's outgoing order is [b, d]
    g = make("a", "b", "d")
    edge(g["a"], g["b"])
    edge(g["a"], g["d"])
    edge(g["d"], g["b"])
    result = topological_ordering([g["a"], g["b"], g["d"]])
    assert names(result) == ["a", "d", "b"]


def test_no_duplicates_with_many_paths():
    g = make("a", "b", "c", "d")
    edge(g["a"], g["b"])
    edge(g["a"], g["c"])
    edge(g["a"], g["d"])
    edge(g["b"], g["d"])
    edge(g["c"], g["d"])
    nodes = [g["a"], g["b"], g["c"], g["d"]]
    result = topological_ordering(nodes)
    assert names(result) == ["a", "b", "c", "d"]
    assert_valid(result, nodes)


def test_disconnected_components():
    g = make("a", "b", "c", "d")
    edge(g["a"], g["b"])
    edge(g["c"], g["d"])
    nodes = [g["a"], g["c"], g["b"], g["d"]]
    result = topological_ordering(nodes)
    assert names(result) == ["a", "c", "b", "d"]
    assert_valid(result, nodes)


def test_fan_out():
    g = make("root", "x", "y", "z")
    for k in ("x", "y", "z"):
        edge(g["root"], g[k])
    nodes = [g["z"], g["y"], g["x"], g["root"]]
    result = topological_ordering(nodes)
    assert names(result) == ["root", "x", "y", "z"]


def test_fan_in():
    g = make("x", "y", "z", "sink")
    for k in ("x", "y", "z"):
        edge(g[k], g["sink"])
    nodes = [g["sink"], g["x"], g["y"], g["z"]]
    result = topological_ordering(nodes)
    assert names(result) == ["x", "y", "z", "sink"]


def test_returns_same_objects_and_does_not_mutate_input():
    g = make("a", "b", "c")
    edge(g["a"], g["b"])
    edge(g["b"], g["c"])
    nodes = [g["c"], g["b"], g["a"]]
    result = topological_ordering(nodes)
    assert nodes == [g["c"], g["b"], g["a"]]
    assert result[0] is g["a"]
    assert result[1] is g["b"]
    assert result[2] is g["c"]


def test_layered_graph_valid_and_complete():
    g = make("a", "b", "c", "d", "e", "f")
    edge(g["a"], g["c"])
    edge(g["b"], g["c"])
    edge(g["b"], g["d"])
    edge(g["c"], g["e"])
    edge(g["d"], g["e"])
    edge(g["e"], g["f"])
    nodes = [g[k] for k in ("f", "e", "d", "c", "b", "a")]
    result = topological_ordering(nodes)
    assert_valid(result, nodes)
    assert names(result) == ["b", "a", "c", "d", "e", "f"] or \
        names(result) == ["a", "b", "c", "d", "e", "f"] or \
        names(result) == ["b", "a", "d", "c", "e", "f"]
    assert names(result)[-1] == "f"
    assert names(result)[-2] == "e"


def test_layered_graph_exact_order():
    g = make("a", "b", "c", "d", "e", "f")
    edge(g["a"], g["c"])
    edge(g["b"], g["c"])
    edge(g["b"], g["d"])
    edge(g["c"], g["e"])
    edge(g["d"], g["e"])
    edge(g["e"], g["f"])
    nodes = [g[k] for k in ("f", "e", "d", "c", "b", "a")]
    # roots: b, a ; b -> c (a not placed yet? ordered=[b,a] so yes), d ; then e, f
    assert names(topological_ordering(nodes)) == ["b", "a", "c", "d", "e", "f"]

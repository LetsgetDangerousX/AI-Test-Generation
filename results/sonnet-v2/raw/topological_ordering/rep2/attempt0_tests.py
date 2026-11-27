import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make_nodes(*names):
    return {name: Node(value=name, incoming_nodes=[], outgoing_nodes=[]) for name in names}


def connect(nodes, *edges):
    for source, target in edges:
        nodes[source].outgoing_nodes.append(nodes[target])
        nodes[target].incoming_nodes.append(nodes[source])


def values(result):
    return [node.value for node in result]


def assert_valid_order(nodes, result):
    ordered = list(result)
    assert len(ordered) == len(nodes)
    assert set(ordered) == set(nodes)
    position = {node: index for index, node in enumerate(ordered)}
    for node in nodes:
        for successor in node.outgoing_nodes:
            assert position[node] < position[successor]


def test_empty_input():
    assert list(topological_ordering([])) == []


def test_single_node():
    n = make_nodes("a")
    assert list(topological_ordering([n["a"]])) == [n["a"]]


def test_isolated_nodes_keep_input_order():
    n = make_nodes("c", "a", "b")
    result = topological_ordering([n["c"], n["a"], n["b"]])
    assert values(result) == ["c", "a", "b"]


@pytest.mark.parametrize(
    "input_order",
    [
        ["a", "b", "c"],
        ["c", "b", "a"],
        ["b", "c", "a"],
        ["b", "a", "c"],
        ["c", "a", "b"],
        ["a", "c", "b"],
    ],
)
def test_chain_in_any_input_order(input_order):
    n = make_nodes("a", "b", "c")
    connect(n, ("a", "b"), ("b", "c"))
    result = topological_ordering([n[name] for name in input_order])
    assert values(result) == ["a", "b", "c"]


def test_result_contains_original_node_objects():
    n = make_nodes("a", "b")
    connect(n, ("a", "b"))
    result = list(topological_ordering([n["b"], n["a"]]))
    assert result[0] is n["a"]
    assert result[1] is n["b"]


def test_fan_out_follows_outgoing_order():
    n = make_nodes("root", "x", "y", "z")
    connect(n, ("root", "y"), ("root", "z"), ("root", "x"))
    result = topological_ordering([n["x"], n["y"], n["z"], n["root"]])
    assert values(result) == ["root", "y", "z", "x"]


def test_fan_in_waits_for_all_predecessors():
    n = make_nodes("a", "b", "c", "sink")
    connect(n, ("a", "sink"), ("b", "sink"), ("c", "sink"))
    result = topological_ordering([n["sink"], n["a"], n["b"], n["c"]])
    assert values(result) == ["a", "b", "c", "sink"]


def test_diamond():
    n = make_nodes("a", "b", "c", "d")
    connect(n, ("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"))
    result = topological_ordering([n["d"], n["c"], n["b"], n["a"]])
    assert values(result) == ["a", "b", "c", "d"]


def test_shortcut_edge_does_not_place_node_early():
    n = make_nodes("a", "b", "c", "d")
    connect(n, ("a", "d"), ("a", "b"), ("b", "c"), ("c", "d"))
    result = topological_ordering([n["d"], n["c"], n["b"], n["a"]])
    assert values(result) == ["a", "b", "c", "d"]


def test_sources_of_unequal_depth_joining():
    n = make_nodes("s1", "s2", "m", "end")
    connect(n, ("s1", "end"), ("s2", "m"), ("m", "end"))
    result = topological_ordering([n["end"], n["s1"], n["m"], n["s2"]])
    assert values(result) == ["s1", "s2", "m", "end"]


def test_disconnected_components():
    n = make_nodes("a", "b", "x", "y", "lone")
    connect(n, ("a", "b"), ("x", "y"))
    result = topological_ordering(
        [n["y"], n["x"], n["lone"], n["b"], n["a"]]
    )
    assert values(result) == ["x", "lone", "a", "y", "b"]


def test_duplicate_edges_do_not_duplicate_nodes():
    n = make_nodes("a", "b")
    connect(n, ("a", "b"), ("a", "b"))
    result = topological_ordering([n["a"], n["b"]])
    assert values(result) == ["a", "b"]


def test_complete_dag():
    names = ["a", "b", "c", "d", "e"]
    n = make_nodes(*names)
    connect(
        n,
        *[(u, v) for i, u in enumerate(names) for v in names[i + 1:]],
    )
    result = topological_ordering([n[name] for name in reversed(names)])
    assert values(result) == names


def test_long_chain():
    names = list(range(200))
    n = make_nodes(*names)
    connect(n, *[(i, i + 1) for i in range(199)])
    result = topological_ordering([n[i] for i in reversed(names)])
    assert values(result) == names


@pytest.mark.parametrize("seed", range(15))
def test_random_dags_produce_valid_order(seed):
    rng = random.Random(seed)
    names = list(range(15))
    n = make_nodes(*names)
    edges = [(i, j) for i in names for j in names[i + 1:] if rng.random() < 0.25]
    rng.shuffle(edges)
    connect(n, *edges)
    nodes = list(n.values())
    rng.shuffle(nodes)
    assert_valid_order(nodes, topological_ordering(nodes))


def test_input_and_edges_are_not_mutated():
    n = make_nodes("a", "b", "c")
    connect(n, ("a", "b"), ("b", "c"))
    nodes = [n["c"], n["b"], n["a"]]
    topological_ordering(nodes)
    assert nodes == [n["c"], n["b"], n["a"]]
    assert n["a"].incoming_nodes == []
    assert n["a"].outgoing_nodes == [n["b"]]
    assert n["b"].incoming_nodes == [n["a"]]
    assert n["b"].outgoing_nodes == [n["c"]]
    assert n["c"].incoming_nodes == [n["b"]]
    assert n["c"].outgoing_nodes == []


def test_repeated_calls_give_same_result():
    n = make_nodes("a", "b", "c")
    connect(n, ("a", "c"), ("b", "c"))
    nodes = [n["a"], n["b"], n["c"]]
    first = values(topological_ordering(nodes))
    second = values(topological_ordering(nodes))
    assert first == ["a", "b", "c"]
    assert second == first


def test_tuple_input():
    n = make_nodes("a", "b")
    connect(n, ("a", "b"))
    assert values(topological_ordering((n["b"], n["a"]))) == ["a", "b"]


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        topological_ordering(bad_input)


def test_objects_without_edges_attributes_raise_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])

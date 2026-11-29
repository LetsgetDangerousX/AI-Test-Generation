import itertools
import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make_nodes(*names):
    """Create nodes with fresh edge lists (Node's list defaults are shared)."""
    return [Node(value=name, incoming_nodes=[], outgoing_nodes=[]) for name in names]


def connect(source, target):
    source.outgoing_nodes.append(target)
    target.incoming_nodes.append(source)


def build(names, edges):
    by_name = dict(zip(names, make_nodes(*names)))
    for source, target in edges:
        connect(by_name[source], by_name[target])
    return by_name


def run(by_name, input_order):
    result = topological_ordering([by_name[name] for name in input_order])
    return [node.value for node in result]


def assert_valid_ordering(result, nodes):
    result = list(result)
    assert len(result) == len(nodes)
    assert set(result) == set(nodes)
    position = {node: index for index, node in enumerate(result)}
    for node in nodes:
        for successor in node.outgoing_nodes:
            assert position[node] < position[successor]


def test_empty_input():
    assert list(topological_ordering([])) == []


def test_single_node_returns_that_object():
    (a,) = make_nodes("a")
    result = list(topological_ordering([a]))
    assert len(result) == 1
    assert result[0] is a


def test_isolated_nodes_keep_input_order():
    graph = build("abc", [])
    assert run(graph, "cab") == ["c", "a", "b"]


@pytest.mark.parametrize("input_order", list(itertools.permutations("abc")))
def test_chain_for_every_input_order(input_order):
    graph = build("abc", [("a", "b"), ("b", "c")])
    assert run(graph, input_order) == ["a", "b", "c"]


@pytest.mark.parametrize("input_order", list(itertools.permutations("abcd")))
def test_diamond_for_every_input_order(input_order):
    graph = build("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    assert run(graph, input_order) == ["a", "b", "c", "d"]


def test_successors_follow_outgoing_edge_order():
    graph = build("abc", [("a", "c"), ("a", "b")])
    assert run(graph, "abc") == ["a", "c", "b"]


def test_sources_follow_input_order():
    graph = build("abc", [("a", "c"), ("b", "c")])
    assert run(graph, "cba") == ["b", "a", "c"]


def test_node_waits_for_all_predecessors():
    graph = build("abc", [("a", "c"), ("a", "b"), ("b", "c")])
    assert run(graph, "cba") == ["a", "b", "c"]


def test_node_waits_for_longer_branch():
    graph = build(
        "abcde",
        [("a", "e"), ("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")],
    )
    assert run(graph, "edcba") == ["a", "b", "c", "d", "e"]


def test_shared_successor_of_two_sources_appears_once():
    graph = build("abc", [("a", "c"), ("b", "c")])
    assert run(graph, "abc") == ["a", "b", "c"]


def test_successor_ready_while_processing_first_source():
    graph = build("abcd", [("a", "c"), ("a", "d"), ("b", "d")])
    assert run(graph, "abcd") == ["a", "b", "c", "d"]


def test_breadth_first_order_across_components():
    graph = build("abcdef", [("a", "b"), ("b", "c"), ("d", "e"), ("e", "f")])
    assert run(graph, "abcdef") == ["a", "d", "b", "e", "c", "f"]


def test_duplicate_edge_does_not_duplicate_node():
    graph = build("ab", [("a", "b"), ("a", "b")])
    assert run(graph, "ab") == ["a", "b"]


def test_nodes_with_equal_values_are_distinct():
    first, second = make_nodes("same", "same")
    connect(first, second)
    result = list(topological_ordering([second, first]))
    assert len(result) == 2
    assert result[0] is first
    assert result[1] is second


def test_input_list_and_edges_are_not_modified():
    a, b, c = make_nodes("a", "b", "c")
    connect(a, b)
    connect(b, c)
    nodes = [c, b, a]
    topological_ordering(nodes)
    assert nodes == [c, b, a]
    assert a.incoming_nodes == []
    assert a.outgoing_nodes == [b]
    assert b.incoming_nodes == [a]
    assert b.outgoing_nodes == [c]
    assert c.incoming_nodes == [b]
    assert c.outgoing_nodes == []


def test_repeated_calls_give_same_result():
    graph = build("abc", [("a", "b"), ("a", "c")])
    assert run(graph, "abc") == ["a", "b", "c"]
    assert run(graph, "abc") == ["a", "b", "c"]


def test_tuple_input():
    a, b = make_nodes("a", "b")
    connect(a, b)
    assert list(topological_ordering((b, a))) == [a, b]


def test_long_chain_in_reverse_input_order():
    nodes = make_nodes(*range(200))
    for source, target in zip(nodes, nodes[1:]):
        connect(source, target)
    result = topological_ordering(nodes[::-1])
    assert [node.value for node in result] == list(range(200))


@pytest.mark.parametrize("seed", range(10))
def test_random_dags_produce_valid_ordering(seed):
    rng = random.Random(seed)
    nodes = make_nodes(*range(30))
    for i, j in itertools.combinations(range(30), 2):
        if rng.random() < 0.15:
            connect(nodes[i], nodes[j])
    shuffled = nodes[:]
    rng.shuffle(shuffled)
    assert_valid_ordering(topological_ordering(shuffled), nodes)


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_ordering(None)


def test_object_without_edges_attribute_raises_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])

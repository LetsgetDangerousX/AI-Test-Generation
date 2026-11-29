import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make_nodes(names, edges=()):
    """Build fresh nodes (no shared default lists) and connect them."""
    nodes = {
        name: Node(value=name, incoming_nodes=[], outgoing_nodes=[])
        for name in names
    }
    for source, target in edges:
        nodes[source].outgoing_nodes.append(nodes[target])
        nodes[target].incoming_nodes.append(nodes[source])
    return nodes


def order_values(nodes, input_order):
    result = topological_ordering([nodes[name] for name in input_order])
    return [node.value for node in result]


def assert_topological(result, nodes):
    assert len(result) == len(nodes)
    assert set(result) == set(nodes)
    position = {node: index for index, node in enumerate(result)}
    for node in nodes:
        for successor in node.outgoing_nodes:
            assert position[node] < position[successor]


def test_empty_input():
    assert list(topological_ordering([])) == []


def test_single_node_returns_that_object():
    node = make_nodes("a")["a"]
    result = list(topological_ordering([node]))
    assert len(result) == 1
    assert result[0] is node


@pytest.mark.parametrize("input_order", ["abc", "cba", "bac"])
def test_isolated_nodes_keep_input_order(input_order):
    nodes = make_nodes("abc")
    assert order_values(nodes, input_order) == list(input_order)


@pytest.mark.parametrize("input_order", ["ab", "ba"])
def test_single_edge(input_order):
    nodes = make_nodes("ab", [("a", "b")])
    assert order_values(nodes, input_order) == ["a", "b"]


@pytest.mark.parametrize(
    "input_order", ["abcd", "dcba", "bdac", "cadb"]
)
def test_chain_in_any_input_order(input_order):
    nodes = make_nodes("abcd", [("a", "b"), ("b", "c"), ("c", "d")])
    assert order_values(nodes, input_order) == ["a", "b", "c", "d"]


@pytest.mark.parametrize("input_order", ["abcd", "dcba", "dbca"])
def test_diamond(input_order):
    nodes = make_nodes(
        "abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]
    )
    assert order_values(nodes, input_order) == ["a", "b", "c", "d"]


def test_successors_follow_outgoing_edge_order():
    nodes = make_nodes("abcd", [("a", "d"), ("a", "b"), ("a", "c")])
    assert order_values(nodes, "abcd") == ["a", "d", "b", "c"]


@pytest.mark.parametrize(
    "input_order, expected",
    [("abc", ["a", "b", "c"]), ("bac", ["b", "a", "c"]),
     ("cba", ["b", "a", "c"])],
)
def test_node_with_two_root_parents(input_order, expected):
    nodes = make_nodes("abc", [("a", "c"), ("b", "c")])
    assert order_values(nodes, input_order) == expected


def test_waits_for_all_parents_at_different_depths():
    nodes = make_nodes(
        "abcde", [("a", "e"), ("b", "c"), ("c", "d"), ("d", "e")]
    )
    assert order_values(nodes, "eabcd") == ["a", "b", "c", "d", "e"]


def test_shortcut_edge_visited_before_intermediate_node():
    nodes = make_nodes("abc", [("a", "c"), ("a", "b"), ("b", "c")])
    assert order_values(nodes, "cab") == ["a", "b", "c"]


@pytest.mark.parametrize(
    "input_order, expected",
    [
        ("abcde", ["a", "b", "c", "d", "e"]),
        ("edcba", ["b", "a", "d", "c", "e"]),
    ],
)
def test_breadth_first_order_across_components(input_order, expected):
    nodes = make_nodes("abcde", [("a", "c"), ("b", "d"), ("c", "e")])
    assert order_values(nodes, input_order) == expected


def test_all_roots_come_first():
    nodes = make_nodes("abcd", [("a", "b"), ("c", "d")])
    assert order_values(nodes, "abcd") == ["a", "c", "b", "d"]


def test_duplicate_edges_do_not_duplicate_nodes():
    nodes = make_nodes("ab", [("a", "b"), ("a", "b")])
    assert order_values(nodes, "ab") == ["a", "b"]


def test_nodes_with_equal_values_are_distinct():
    first = Node(value=1, incoming_nodes=[], outgoing_nodes=[])
    second = Node(value=1, incoming_nodes=[], outgoing_nodes=[])
    first.outgoing_nodes.append(second)
    second.incoming_nodes.append(first)
    assert list(topological_ordering([second, first])) == [first, second]


def test_input_and_edges_are_not_mutated():
    nodes = make_nodes("abc", [("a", "b"), ("b", "c")])
    a, b, c = nodes["a"], nodes["b"], nodes["c"]
    given = [c, b, a]
    result = topological_ordering(given)
    assert result is not given
    assert given == [c, b, a]
    assert a.incoming_nodes == []
    assert a.outgoing_nodes == [b]
    assert b.incoming_nodes == [a]
    assert b.outgoing_nodes == [c]
    assert c.incoming_nodes == [b]
    assert c.outgoing_nodes == []


def test_repeated_calls_give_same_result():
    nodes = make_nodes("abc", [("a", "b"), ("a", "c")])
    given = list(nodes.values())
    first = list(topological_ordering(given))
    second = list(topological_ordering(given))
    assert first == second == given


def test_long_chain_given_in_reverse():
    names = list(range(200))
    nodes = make_nodes(names, [(i, i + 1) for i in range(199)])
    assert order_values(nodes, names[::-1]) == names


@pytest.mark.parametrize("seed", range(10))
def test_random_dag_produces_valid_ordering(seed):
    rng = random.Random(seed)
    names = list(range(25))
    edges = [
        (i, j) for i in names for j in names
        if i < j and rng.random() < 0.15
    ]
    rng.shuffle(edges)
    nodes = make_nodes(names, edges)
    given = list(nodes.values())
    rng.shuffle(given)
    assert_topological(list(topological_ordering(given)), given)


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_ordering(None)


def test_non_node_element_raises_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])

import pytest

from node import Node
from topological_ordering import topological_ordering


def make(n):
    return [Node(value=i, incoming_nodes=[], outgoing_nodes=[]) for i in range(n)]


def edge(a, b):
    a.outgoing_nodes.append(b)
    b.incoming_nodes.append(a)


def assert_valid(result, nodes):
    assert len(result) == len(nodes)
    assert set(result) == set(nodes)
    pos = {n: i for i, n in enumerate(result)}
    for n in nodes:
        for m in n.outgoing_nodes:
            assert pos[n] < pos[m]


def test_empty():
    assert list(topological_ordering([])) == []


def test_single_node():
    (a,) = make(1)
    assert list(topological_ordering([a])) == [a]


def test_chain():
    a, b, c = make(3)
    edge(a, b)
    edge(b, c)
    assert list(topological_ordering([a, b, c])) == [a, b, c]


def test_chain_input_reversed():
    a, b, c = make(3)
    edge(a, b)
    edge(b, c)
    assert list(topological_ordering([c, b, a])) == [a, b, c]


def test_diamond_exact():
    a, b, c, d = make(4)
    edge(a, b)
    edge(a, c)
    edge(b, d)
    edge(c, d)
    assert list(topological_ordering([a, b, c, d])) == [a, b, c, d]


def test_diamond_shuffled_input_valid():
    a, b, c, d = make(4)
    edge(a, b)
    edge(a, c)
    edge(b, d)
    edge(c, d)
    nodes = [d, c, b, a]
    res = topological_ordering(nodes)
    assert_valid(res, nodes)
    assert res[0] is a and res[-1] is d


def test_two_roots_join():
    r1, r2, x = make(3)
    edge(r1, x)
    edge(r2, x)
    assert list(topological_ordering([r1, r2, x])) == [r1, r2, x]


def test_node_waits_for_all_predecessors():
    a, b, c = make(3)
    edge(a, c)
    edge(a, b)
    edge(b, c)
    res = topological_ordering([a, b, c])
    assert list(res) == [a, b, c]


def test_disconnected_nodes_keep_input_order():
    a, b, c = make(3)
    assert list(topological_ordering([b, c, a])) == [b, c, a]


def test_fan_out():
    nodes = make(6)
    root = nodes[0]
    for ch in nodes[1:]:
        edge(root, ch)
    assert list(topological_ordering(nodes)) == nodes


def test_fan_in():
    nodes = make(6)
    sink = nodes[-1]
    for r in nodes[:-1]:
        edge(r, sink)
    assert list(topological_ordering(nodes)) == nodes


def test_long_chain():
    nodes = make(100)
    for i in range(99):
        edge(nodes[i], nodes[i + 1])
    assert list(topological_ordering(list(reversed(nodes)))) == nodes


def test_no_duplicates_with_multiple_paths():
    a, b, c, d = make(4)
    edge(a, b)
    edge(a, c)
    edge(a, d)
    edge(b, d)
    edge(c, d)
    res = topological_ordering([a, b, c, d])
    assert len(res) == 4
    assert len(set(res)) == 4
    assert_valid(res, [a, b, c, d])


def test_two_separate_components():
    a, b, c, d = make(4)
    edge(a, b)
    edge(c, d)
    res = topological_ordering([a, c, b, d])
    assert_valid(res, [a, b, c, d])
    assert list(res) == [a, c, b, d]


def test_layered_graph_valid():
    n = make(7)
    edges = [(0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 6), (5, 6)]
    for i, j in edges:
        edge(n[i], n[j])
    res = topological_ordering(n)
    assert_valid(res, n)


def test_does_not_mutate_input_list():
    a, b = make(2)
    edge(a, b)
    nodes = [b, a]
    topological_ordering(nodes)
    assert nodes == [b, a]

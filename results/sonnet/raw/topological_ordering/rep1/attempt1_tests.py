import pytest

from node import Node
from topological_ordering import topological_ordering


def make_nodes(names, edges):
    """Create fresh Nodes (avoiding shared mutable defaults) and wire edges in the given order."""
    nodes = {n: Node(value=n, incoming_nodes=[], outgoing_nodes=[]) for n in names}
    for src, dst in edges:
        nodes[src].outgoing_nodes.append(nodes[dst])
        nodes[dst].incoming_nodes.append(nodes[src])
    return nodes


def values(result):
    return [n.value for n in result]


def assert_valid_topological(result, nodes_list):
    res = list(result)
    assert len(res) == len(nodes_list)
    assert set(map(id, res)) == set(map(id, nodes_list))
    pos = {id(n): i for i, n in enumerate(res)}
    for n in nodes_list:
        for m in n.outgoing_nodes:
            assert pos[id(n)] < pos[id(m)]


def test_empty():
    assert list(topological_ordering([])) == []


def test_single_node():
    g = make_nodes("a", [])
    result = topological_ordering([g["a"]])
    assert list(result) == [g["a"]]


def test_chain():
    g = make_nodes("abc", [("a", "b"), ("b", "c")])
    result = topological_ordering([g["a"], g["b"], g["c"]])
    assert values(result) == ["a", "b", "c"]


def test_chain_reverse_input_order():
    g = make_nodes("abc", [("a", "b"), ("b", "c")])
    result = topological_ordering([g["c"], g["b"], g["a"]])
    assert values(result) == ["a", "b", "c"]


def test_independent_nodes_preserve_input_order():
    g = make_nodes("abc", [])
    result = topological_ordering([g["b"], g["c"], g["a"]])
    assert values(result) == ["b", "c", "a"]


def test_diamond():
    g = make_nodes("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    result = topological_ordering([g["d"], g["c"], g["b"], g["a"]])
    assert values(result) == ["a", "b", "c", "d"]


def test_join_two_roots():
    g = make_nodes("abc", [("a", "c"), ("b", "c")])
    result = topological_ordering([g["c"], g["a"], g["b"]])
    assert values(result) == ["a", "b", "c"]


def test_node_waits_for_all_predecessors():
    g = make_nodes("abc", [("a", "c"), ("a", "b"), ("b", "c")])
    result = topological_ordering([g["a"], g["b"], g["c"]])
    assert values(result) == ["a", "b", "c"]


def test_node_waits_for_all_predecessors_other_edge_order():
    g = make_nodes("abc", [("a", "b"), ("a", "c"), ("b", "c")])
    result = topological_ordering([g["c"], g["b"], g["a"]])
    assert values(result) == ["a", "b", "c"]


def test_no_duplicates_with_multiple_paths():
    g = make_nodes("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("a", "d")])
    result = topological_ordering(list(g.values()))
    assert len(result) == 4
    assert values(result) == ["a", "b", "c", "d"]


def test_duplicate_edges_no_duplicate_output():
    g = make_nodes("ab", [("a", "b"), ("a", "b")])
    result = topological_ordering([g["a"], g["b"]])
    assert values(result) == ["a", "b"]


def test_two_components():
    g = make_nodes("abcd", [("a", "b"), ("c", "d")])
    result = topological_ordering([g["a"], g["b"], g["c"], g["d"]])
    assert values(result) == ["a", "c", "b", "d"]


def test_root_with_fanout():
    g = make_nodes("abcd", [("a", "b"), ("a", "c"), ("a", "d")])
    result = topological_ordering([g["a"], g["b"], g["c"], g["d"]])
    assert values(result) == ["a", "b", "c", "d"]


def test_deep_chain_after_join():
    g = make_nodes("abcde", [("a", "c"), ("b", "c"), ("c", "d"), ("d", "e")])
    # roots are collected in input order: b before a
    result = topological_ordering([g[x] for x in "edcba"])
    assert values(result) == ["b", "a", "c", "d", "e"]


def test_deep_chain_after_join_forward_order():
    g = make_nodes("abcde", [("a", "c"), ("b", "c"), ("c", "d"), ("d", "e")])
    result = topological_ordering([g[x] for x in "abcde"])
    assert values(result) == ["a", "b", "c", "d", "e"]


def test_larger_dag_valid():
    names = list(range(10))
    edges = [(0, 3), (1, 3), (1, 4), (2, 4), (3, 5), (4, 5), (5, 6),
             (3, 7), (6, 8), (7, 8), (2, 9), (8, 9)]
    g = make_nodes(names, edges)
    nodes_list = [g[n] for n in reversed(names)]
    result = topological_ordering(nodes_list)
    assert_valid_topological(result, nodes_list)


@pytest.mark.parametrize("order", [
    "abcd", "dcba", "bdac", "cabd",
])
def test_diamond_valid_any_input_order(order):
    g = make_nodes("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    nodes_list = [g[x] for x in order]
    result = topological_ordering(nodes_list)
    assert_valid_topological(result, nodes_list)
    assert result[0] is g["a"]
    assert result[-1] is g["d"]

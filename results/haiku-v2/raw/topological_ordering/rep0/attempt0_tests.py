import itertools
import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make(value):
    # Fresh lists per node: the Node defaults are shared mutable lists.
    return Node(value, incoming_nodes=[], outgoing_nodes=[])


def link(src, dst):
    src.outgoing_nodes.append(dst)
    dst.incoming_nodes.append(src)


def build(names, edges):
    by_name = {name: make(name) for name in names}
    for a, b in edges:
        link(by_name[a], by_name[b])
    return by_name


def values(nodes):
    return [n.value for n in nodes]


def assert_valid_order(result, nodes, edges_by_index):
    """Check every node appears exactly once and each edge u->v has u before v."""
    assert len(result) == len(nodes)
    assert sorted(map(id, result)) == sorted(map(id, nodes))
    pos = {id(n): i for i, n in enumerate(result)}
    for u, v in edges_by_index:
        assert pos[id(nodes[u])] < pos[id(nodes[v])]


# ---------- empty and trivial inputs ----------

def test_empty_input_returns_empty_list():
    assert topological_ordering([]) == []


def test_single_isolated_node_returned():
    n = make("a")
    result = topological_ordering([n])
    assert values(result) == ["a"]
    assert result[0] is n


@pytest.mark.parametrize(
    "names",
    [["a"], ["a", "b"], ["c", "a", "b"], ["z", "y", "x", "w"], ["q", "p", "o", "n", "m"]],
)
def test_isolated_nodes_keep_input_order(names):
    nodes = [make(n) for n in names]
    assert values(topological_ordering(nodes)) == names


# ---------- simple dependency shapes ----------

def test_chain_in_topological_order():
    g = build("abcd", [("a", "b"), ("b", "c"), ("c", "d")])
    nodes = [g[k] for k in "abcd"]
    assert values(topological_ordering(nodes)) == ["a", "b", "c", "d"]


def test_chain_in_reverse_input_order():
    g = build("abcd", [("a", "b"), ("b", "c"), ("c", "d")])
    nodes = [g[k] for k in "dcba"]
    assert values(topological_ordering(nodes)) == ["a", "b", "c", "d"]


@pytest.mark.parametrize("perm", list(itertools.permutations("abc")))
def test_chain_of_three_any_input_order(perm):
    g = build("abc", [("a", "b"), ("b", "c")])
    nodes = [g[k] for k in perm]
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


@pytest.mark.parametrize("perm", list(itertools.permutations("abcd")))
def test_diamond_any_input_order(perm):
    g = build("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    nodes = [g[k] for k in perm]
    assert values(topological_ordering(nodes)) == ["a", "b", "c", "d"]


@pytest.mark.parametrize(
    "order, expected",
    [
        (["a", "b", "c"], ["a", "b", "c"]),
        (["c", "b", "a"], ["b", "a", "c"]),
        (["b", "c", "a"], ["b", "a", "c"]),
    ],
)
def test_two_sources_joining_into_one_sink(order, expected):
    g = build("abc", [("a", "c"), ("b", "c")])
    nodes = [g[k] for k in order]
    assert values(topological_ordering(nodes)) == expected


@pytest.mark.parametrize(
    "order, expected",
    [
        (["d", "c", "b", "a"], ["b", "a", "c", "d"]),
        (["a", "b", "c", "d"], ["a", "b", "c", "d"]),
    ],
)
def test_sink_waits_for_all_predecessors(order, expected):
    # d depends on b and c; c depends on a.
    g = build("abcd", [("a", "c"), ("b", "d"), ("c", "d")])
    nodes = [g[k] for k in order]
    assert values(topological_ordering(nodes)) == expected


def test_transitive_edge_does_not_break_order():
    g = build("abc", [("a", "b"), ("a", "c"), ("b", "c")])
    nodes = [g["c"], g["b"], g["a"]]
    assert values(topological_ordering(nodes)) == ["a", "b", "c"]


def test_disconnected_components_interleave_by_source():
    g = build("abcd", [("a", "b"), ("c", "d")])
    nodes = [g[k] for k in "abcd"]
    assert values(topological_ordering(nodes)) == ["a", "c", "b", "d"]


def test_isolated_node_mixed_with_chain():
    g = build(["x", "a", "b", "y"], [("a", "b")])
    nodes = [g["x"], g["a"], g["b"], g["y"]]
    assert values(topological_ordering(nodes)) == ["x", "a", "y", "b"]


def test_fan_out_from_single_root_follows_edge_order():
    leaves = [f"l{i}" for i in range(5)]
    g = build(["root"] + leaves, [("root", leaf) for leaf in leaves])
    nodes = [g[leaf] for leaf in reversed(leaves)] + [g["root"]]
    assert values(topological_ordering(nodes)) == ["root"] + leaves


def test_fan_in_sink_placed_after_all_sources():
    sources = [f"s{i}" for i in range(6)]
    g = build(sources + ["sink"], [(s, "sink") for s in sources])
    nodes = [g[s] for s in sources] + [g["sink"]]
    assert values(topological_ordering(nodes)) == sources + ["sink"]


# ---------- larger structures ----------

def test_long_shuffled_chain_is_fully_ordered():
    n = 300
    names = list(range(n))
    edges = [(i, i + 1) for i in range(n - 1)]
    g = build(names, edges)
    order = list(names)
    random.Random(7).shuffle(order)
    nodes = [g[i] for i in order]
    assert values(topological_ordering(nodes)) == names


def test_wide_fan_out_shuffled_input():
    leaves = list(range(200))
    g = build(["root"] + leaves, [("root", leaf) for leaf in leaves])
    order = list(leaves)
    random.Random(3).shuffle(order)
    nodes = [g[leaf] for leaf in order] + [g["root"]]
    # Only root is a source; leaves are appended in root's outgoing order.
    assert values(topological_ordering(nodes)) == ["root"] + leaves


@pytest.mark.parametrize("seed", range(20))
def test_random_dag_respects_all_edges(seed):
    n = 30
    rng = random.Random(seed)
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.2]
    nodes = [make(i) for i in range(n)]
    for i, j in edges:
        link(nodes[i], nodes[j])
    order = list(range(n))
    rng.shuffle(order)
    inputs = [nodes[i] for i in order]
    result = topological_ordering(inputs)
    assert_valid_order(result, nodes, edges)


@pytest.mark.parametrize("seed", range(5))
def test_random_dag_is_deterministic_for_same_input(seed):
    n = 25
    rng = random.Random(seed)
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.25]
    nodes = [make(i) for i in range(n)]
    for i, j in edges:
        link(nodes[i], nodes[j])
    first = values(topological_ordering(nodes))
    second = values(topological_ordering(nodes))
    assert first == second


# ---------- inputs and side effects ----------

def test_input_list_is_not_modified():
    g = build("abcd", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    nodes = [g["d"], g["c"], g["b"], g["a"]]
    snapshot = list(nodes)
    topological_ordering(nodes)
    assert nodes == snapshot


def test_repeated_calls_give_same_result():
    g = build("abc", [("a", "b"), ("b", "c")])
    nodes = [g["c"], g["a"], g["b"]]
    assert values(topological_ordering(nodes)) == values(topological_ordering(nodes))


def test_tuple_input_accepted():
    g = build("ab", [("a", "b")])
    result = topological_ordering((g["b"], g["a"]))
    assert values(result) == ["a", "b"]


def test_generator_input_accepted():
    g = build("ab", [("a", "b")])
    result = topological_ordering(n for n in [g["b"], g["a"]])
    assert values(result) == ["a", "b"]


# ---------- error conditions ----------

@pytest.mark.parametrize("bad", [None, 5, 3.14])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        topological_ordering(bad)


def test_element_without_incoming_nodes_raises_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])


def test_element_without_outgoing_nodes_raises_attribute_error():
    class Partial:
        incoming_nodes = []

    with pytest.raises(AttributeError):
        topological_ordering([Partial()])

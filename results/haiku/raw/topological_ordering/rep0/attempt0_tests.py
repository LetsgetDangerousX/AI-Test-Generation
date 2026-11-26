import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def build_graph(names, edges):
    """Build Node objects with consistent incoming/outgoing lists.

    Each node gets its own fresh lists so the shared mutable default
    arguments in Node.__init__ are never touched.
    """
    nodes = {
        name: Node(value=name, incoming_nodes=[], outgoing_nodes=[])
        for name in names
    }
    for u, v in edges:
        nodes[u].outgoing_nodes.append(nodes[v])
        nodes[v].incoming_nodes.append(nodes[u])
    return nodes


def values(result):
    return [n.value for n in result]


# ---------- empty and trivial inputs ----------

def test_empty_input_returns_empty_list():
    assert topological_ordering([]) == []


def test_single_node_no_edges():
    g = build_graph(["a"], [])
    assert values(topological_ordering([g["a"]])) == ["a"]


def test_two_isolated_nodes_preserve_input_order():
    g = build_graph(["a", "b"], [])
    assert values(topological_ordering([g["b"], g["a"]])) == ["b", "a"]


def test_result_contains_same_node_objects():
    g = build_graph(["a", "b"], [("a", "b")])
    result = topological_ordering([g["a"], g["b"]])
    assert result[0] is g["a"]
    assert result[1] is g["b"]


def test_tuple_input_is_accepted():
    g = build_graph(["a", "b"], [("a", "b")])
    result = topological_ordering((g["a"], g["b"]))
    assert values(result) == ["a", "b"]


def test_result_is_list():
    g = build_graph(["a"], [])
    assert isinstance(topological_ordering([g["a"]]), list)


# ---------- small hand-traced graphs ----------

def test_simple_edge_orders_source_first():
    g = build_graph(["a", "b"], [("a", "b")])
    assert values(topological_ordering([g["b"], g["a"]])) == ["a", "b"]


def test_chain_in_input_order():
    g = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering([g["a"], g["b"], g["c"]])) == ["a", "b", "c"]


def test_chain_in_reversed_input_order():
    g = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    assert values(topological_ordering([g["c"], g["b"], g["a"]])) == ["a", "b", "c"]


def test_diamond_exact_order():
    g = build_graph(
        ["a", "b", "c", "d"],
        [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
    )
    result = topological_ordering([g["d"], g["c"], g["b"], g["a"]])
    assert values(result) == ["a", "b", "c", "d"]


def test_node_with_two_predecessors_reached_from_one_source():
    # Edge a->c is seen before b->c, so c must be skipped on the first
    # visit and appended only after b has been placed.
    g = build_graph(["a", "b", "c"], [("a", "c"), ("a", "b"), ("b", "c")])
    result = topological_ordering([g["c"], g["b"], g["a"]])
    assert values(result) == ["a", "b", "c"]


def test_join_of_two_sources_places_join_after_both():
    g = build_graph(["a", "b", "c"], [("a", "c"), ("b", "c")])
    result = topological_ordering([g["a"], g["b"], g["c"]])
    assert values(result) == ["a", "b", "c"]


def test_multiple_disconnected_components_exact_order():
    g = build_graph(["a", "b", "c", "d"], [("a", "b"), ("c", "d")])
    result = topological_ordering([g["a"], g["b"], g["c"], g["d"]])
    assert values(result) == ["a", "c", "b", "d"]


def test_isolated_node_mixed_with_edge():
    g = build_graph(["x", "a", "b"], [("a", "b")])
    result = topological_ordering([g["x"], g["a"], g["b"]])
    assert values(result) == ["x", "a", "b"]


def test_star_graph_exact_order():
    g = build_graph(
        ["r", "l1", "l2", "l3"],
        [("r", "l1"), ("r", "l2"), ("r", "l3")],
    )
    result = topological_ordering([g["l1"], g["l2"], g["l3"], g["r"]])
    assert values(result) == ["r", "l1", "l2", "l3"]


def test_inverted_star_graph_exact_order():
    g = build_graph(
        ["c", "l1", "l2", "l3"],
        [("l1", "c"), ("l2", "c"), ("l3", "c")],
    )
    result = topological_ordering([g["c"], g["l3"], g["l2"], g["l1"]])
    assert values(result) == ["l3", "l2", "l1", "c"]


# ---------- parametrized structural cases ----------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50])
def test_long_chain_reversed_input_gives_chain_order(n):
    names = list(range(n))
    edges = [(i, i + 1) for i in range(n - 1)]
    g = build_graph(names, edges)
    nodes = [g[i] for i in reversed(names)]
    assert values(topological_ordering(nodes)) == names


@pytest.mark.parametrize("n", [2, 4, 8])
def test_independent_nodes_keep_input_order(n):
    names = [f"n{i}" for i in range(n)]
    g = build_graph(names, [])
    nodes = [g[name] for name in reversed(names)]
    assert values(topological_ordering(nodes)) == list(reversed(names))


# ---------- randomized DAGs with fixed seeds ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3])
@pytest.mark.parametrize("n", [5, 20, 40])
def test_random_dag_produces_valid_topological_order(seed, n):
    rng = random.Random(seed)
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.3:
                edges.append((i, j))
    g = build_graph(list(range(n)), edges)

    input_order = list(range(n))
    rng.shuffle(input_order)
    result = topological_ordering([g[i] for i in input_order])

    result_values = values(result)
    # Every node appears exactly once.
    assert sorted(result_values) == list(range(n))
    # Every edge u->v places u before v.
    position = {v: idx for idx, v in enumerate(result_values)}
    for u, v in edges:
        assert position[u] < position[v], f"edge {u}->{v} violated"


@pytest.mark.parametrize("seed", [7, 11])
def test_random_dag_is_deterministic_across_calls(seed):
    rng = random.Random(seed)
    n = 15
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.25]
    g = build_graph(list(range(n)), edges)
    nodes = [g[i] for i in range(n)]
    first = values(topological_ordering(nodes))
    second = values(topological_ordering(nodes))
    assert first == second


# ---------- side effects ----------

def test_input_list_is_not_modified():
    g = build_graph(["a", "b", "c"], [("a", "b"), ("b", "c")])
    nodes = [g["c"], g["b"], g["a"]]
    snapshot = list(nodes)
    topological_ordering(nodes)
    assert nodes == snapshot


def test_graph_structure_is_not_modified():
    g = build_graph(["a", "b", "c"], [("a", "b"), ("a", "c"), ("b", "c")])
    before = {
        name: (
            [n.value for n in node.incoming_nodes],
            [n.value for n in node.outgoing_nodes],
        )
        for name, node in g.items()
    }
    topological_ordering(list(g.values()))
    after = {
        name: (
            [n.value for n in node.incoming_nodes],
            [n.value for n in node.outgoing_nodes],
        )
        for name, node in g.items()
    }
    assert after == before


# ---------- error conditions ----------

@pytest.mark.parametrize(
    "bad_input, exc",
    [
        (None, TypeError),
        (5, TypeError),
    ],
)
def test_non_iterable_input_raises_type_error(bad_input, exc):
    with pytest.raises(exc):
        topological_ordering(bad_input)


@pytest.mark.parametrize(
    "bad_nodes",
    [
        [object()],
        [None],
    ],
)
def test_elements_without_incoming_nodes_raise_attribute_error(bad_nodes):
    with pytest.raises(AttributeError):
        topological_ordering(bad_nodes)

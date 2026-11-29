import pytest

from depth_first_search import depth_first_search
from node import Node


def make_graph(edges):
    """Build a digraph from {name: [successor names]} and return {name: Node}."""
    names = set(edges)
    for targets in edges.values():
        names.update(targets)
    nodes = {name: Node(value=name, successors=[]) for name in names}
    for name, targets in edges.items():
        nodes[name].successors = [nodes[t] for t in targets]
    return nodes


# --- Trivial cases ---------------------------------------------------------

def test_start_is_goal_returns_true():
    g = make_graph({"a": []})
    assert depth_first_search(g["a"], g["a"]) is True


def test_isolated_distinct_nodes_unreachable():
    g = make_graph({"a": [], "b": []})
    assert depth_first_search(g["a"], g["b"]) is False


def test_direct_edge_reachable():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["a"], g["b"]) is True


def test_reverse_of_direct_edge_unreachable():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["b"], g["a"]) is False


def test_start_with_no_successors_is_not_goal():
    g = make_graph({"a": [], "b": ["a"]})
    assert depth_first_search(g["a"], g["b"]) is False


# --- Chains (parametrized) -------------------------------------------------

@pytest.mark.parametrize("length", [2, 3, 5, 10, 50, 150])
def test_chain_forward_reachable(length):
    edges = {f"c{i}": [f"c{i + 1}"] for i in range(length - 1)}
    edges[f"c{length - 1}"] = []
    g = make_graph(edges)
    assert depth_first_search(g["c0"], g[f"c{length - 1}"]) is True


@pytest.mark.parametrize("length", [2, 3, 5, 10, 50, 150])
def test_chain_backward_unreachable(length):
    edges = {f"c{i}": [f"c{i + 1}"] for i in range(length - 1)}
    edges[f"c{length - 1}"] = []
    g = make_graph(edges)
    assert depth_first_search(g[f"c{length - 1}"], g["c0"]) is False


@pytest.mark.parametrize("length", [3, 5, 20])
def test_chain_middle_node_reachable_from_start(length):
    edges = {f"c{i}": [f"c{i + 1}"] for i in range(length - 1)}
    edges[f"c{length - 1}"] = []
    g = make_graph(edges)
    mid = length // 2
    assert depth_first_search(g["c0"], g[f"c{mid}"]) is True
    assert depth_first_search(g[f"c{mid}"], g["c0"]) is False


# --- Cycles ----------------------------------------------------------------

def test_cycle_unreachable_goal_terminates_false():
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["a"], "d": []})
    assert depth_first_search(g["a"], g["d"]) is False


def test_cycle_reaches_goal_inside_cycle():
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["a"]})
    assert depth_first_search(g["a"], g["c"]) is True
    assert depth_first_search(g["b"], g["a"]) is True


def test_start_inside_cycle_reaches_itself():
    g = make_graph({"a": ["b"], "b": ["a"]})
    assert depth_first_search(g["a"], g["a"]) is True


def test_self_loop_does_not_reach_other_node():
    g = make_graph({"a": ["a", "b"], "b": [], "c": []})
    assert depth_first_search(g["a"], g["c"]) is False
    assert depth_first_search(g["a"], g["b"]) is True


def test_self_loop_only_start_is_goal():
    g = make_graph({"a": ["a"]})
    assert depth_first_search(g["a"], g["a"]) is True


def test_complete_digraph_unreachable_goal_terminates():
    names = [f"n{i}" for i in range(30)]
    g = make_graph({n: [m for m in names if m != n] for n in names})
    g["island"] = Node(value="island", successors=[])
    assert depth_first_search(g["n0"], g["island"]) is False


def test_complete_digraph_reachable_goal():
    names = [f"n{i}" for i in range(30)]
    g = make_graph({n: [m for m in names if m != n] for n in names})
    assert depth_first_search(g["n0"], g["n29"]) is True


# --- Branching and revisits ------------------------------------------------

def test_diamond_reachable_through_both_branches():
    g = make_graph({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"], "e": []})
    assert depth_first_search(g["a"], g["e"]) is True
    assert depth_first_search(g["e"], g["a"]) is False


def test_dead_end_first_branch_then_goal():
    g = make_graph({"a": ["x", "g"], "x": [], "g": []})
    assert depth_first_search(g["a"], g["g"]) is True


def test_goal_behind_dead_end_cycle():
    g = make_graph({"a": ["b", "g"], "b": ["c"], "c": ["b"], "g": []})
    assert depth_first_search(g["a"], g["g"]) is True


def test_goal_reachable_only_via_node_visited_in_other_branch():
    g = make_graph({
        "a": ["b", "c"],
        "b": ["d"],
        "c": ["b"],
        "d": ["g"],
        "g": [],
    })
    assert depth_first_search(g["a"], g["g"]) is True


def test_unreachable_goal_after_exploring_many_branches():
    edges = {"a": [f"m{i}" for i in range(20)]}
    for i in range(20):
        edges[f"m{i}"] = [f"m{(i + 1) % 20}"]
    edges["z"] = []
    g = make_graph(edges)
    assert depth_first_search(g["a"], g["z"]) is False


@pytest.mark.parametrize("fanout", [1, 2, 10, 100, 500])
def test_wide_fanout_goal_last_successor(fanout):
    edges = {"a": [f"d{i}" for i in range(fanout)] + ["g"]}
    for i in range(fanout):
        edges[f"d{i}"] = []
    edges["g"] = []
    g = make_graph(edges)
    assert depth_first_search(g["a"], g["g"]) is True


@pytest.mark.parametrize("fanout", [1, 2, 10, 100, 500])
def test_wide_fanout_goal_absent(fanout):
    edges = {"a": [f"d{i}" for i in range(fanout)]}
    for i in range(fanout):
        edges[f"d{i}"] = []
    edges["g"] = []
    g = make_graph(edges)
    assert depth_first_search(g["a"], g["g"]) is False


# --- Node identity semantics ------------------------------------------------

def test_equal_value_distinct_node_is_not_goal():
    n1 = Node(value="x", successors=[])
    n2 = Node(value="x", successors=[])
    assert depth_first_search(n1, n2) is False


def test_goal_identity_matches_object_not_value():
    goal = Node(value="target", successors=[])
    decoy = Node(value="target", successors=[])
    start = Node(value="s", successors=[decoy])
    assert depth_first_search(start, goal) is False
    start.successors.append(goal)
    assert depth_first_search(start, goal) is True


# --- Graph is not modified and results are stable ---------------------------

def test_search_does_not_mutate_graph():
    g = make_graph({"a": ["b", "c"], "b": ["a"], "c": ["d"], "d": []})
    before = {name: (node.value, list(node.successors)) for name, node in g.items()}
    list_ids = {name: id(node.successors) for name, node in g.items()}

    depth_first_search(g["a"], g["d"])
    depth_first_search(g["a"], g["z"] if "z" in g else Node(value="z", successors=[]))

    after = {name: (node.value, list(node.successors)) for name, node in g.items()}
    assert after == before
    assert {name: id(node.successors) for name, node in g.items()} == list_ids


def test_repeated_calls_give_same_result():
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["a"], "d": []})
    for _ in range(3):
        assert depth_first_search(g["a"], g["c"]) is True
        assert depth_first_search(g["a"], g["d"]) is False


def test_different_goals_same_start_independent():
    g = make_graph({"a": ["b"], "b": [], "c": ["a"]})
    assert depth_first_search(g["a"], g["b"]) is True
    assert depth_first_search(g["a"], g["c"]) is False
    assert depth_first_search(g["c"], g["b"]) is True


# --- Error / boundary conditions ---------------------------------------------

def test_goal_none_never_matches_returns_false():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["a"], None) is False


def test_start_none_raises_attribute_error():
    g = make_graph({"b": []})
    with pytest.raises(AttributeError):
        depth_first_search(None, g["b"])

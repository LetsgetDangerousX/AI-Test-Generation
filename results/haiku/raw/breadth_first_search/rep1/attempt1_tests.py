import pytest

from node import Node
from breadth_first_search import breadth_first_search


def build(edges, names=()):
    """Build a digraph from (src, dst) name pairs.

    Every node gets its own fresh successors list, because Node's
    default arguments are shared mutable lists.
    """
    all_names = list(names)
    for src, dst in edges:
        for name in (src, dst):
            if name not in all_names:
                all_names.append(name)

    graph = {name: Node(value=name, successors=[]) for name in all_names}
    for src, dst in edges:
        graph[src].successors.append(graph[dst])
    return graph


# --- Normal cases -----------------------------------------------------------

def test_start_equals_goal_returns_true():
    g = build([], names=["a"])
    assert breadth_first_search(g["a"], g["a"]) is True


def test_direct_edge_reaches_goal():
    g = build([("a", "b")])
    assert breadth_first_search(g["a"], g["b"]) is True


def test_direct_edge_is_directed():
    g = build([("a", "b")])
    assert breadth_first_search(g["b"], g["a"]) is False


@pytest.mark.parametrize("length", [2, 3, 5, 10, 50])
def test_chain_goal_at_end_is_reachable(length):
    g = build([(i, i + 1) for i in range(length - 1)])
    assert breadth_first_search(g[0], g[length - 1]) is True


@pytest.mark.parametrize("length", [2, 3, 5, 10, 50])
def test_chain_goal_before_start_is_unreachable(length):
    g = build([(i, i + 1) for i in range(length - 1)])
    assert breadth_first_search(g[length - 1], g[0]) is False


def test_chain_intermediate_nodes_are_reachable():
    g = build([(i, i + 1) for i in range(9)])
    for target in range(10):
        assert breadth_first_search(g[0], g[target]) is True


def test_diamond_goal_reachable_through_either_branch():
    g = build([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    assert breadth_first_search(g["a"], g["d"]) is True
    assert breadth_first_search(g["a"], g["b"]) is True
    assert breadth_first_search(g["a"], g["c"]) is True


def test_diamond_fan_in_shared_descendant():
    g = build([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("d", "e")])
    assert breadth_first_search(g["b"], g["e"]) is True
    assert breadth_first_search(g["e"], g["a"]) is False


def test_goal_reachable_only_via_longer_path():
    # a -> b is a dead end; the only route to e is a -> c -> d -> e.
    g = build([("a", "b"), ("a", "c"), ("c", "d"), ("d", "e")])
    assert breadth_first_search(g["a"], g["e"]) is True


def test_goal_in_other_branch_of_tree():
    g = build([("r", "x"), ("r", "y"), ("x", "x1"), ("y", "y1")])
    assert breadth_first_search(g["r"], g["y1"]) is True
    assert breadth_first_search(g["x1"], g["y1"]) is False


def test_wide_star_goal_at_last_successor():
    leaves = [f"leaf{i}" for i in range(1000)]
    g = build([("hub", leaf) for leaf in leaves])
    assert breadth_first_search(g["hub"], g["leaf999"]) is True
    assert breadth_first_search(g["leaf0"], g["hub"]) is False


def test_deep_chain_does_not_recurse_out():
    n = 2000
    g = build([(i, i + 1) for i in range(n - 1)])
    assert breadth_first_search(g[0], g[n - 1]) is True


# --- Cycles -----------------------------------------------------------------

def test_cycle_goal_reachable_around_loop():
    g = build([("a", "b"), ("b", "c"), ("c", "a")])
    assert breadth_first_search(g["a"], g["c"]) is True
    assert breadth_first_search(g["b"], g["a"]) is True


def test_cycle_unreachable_goal_terminates_false():
    g = build([("a", "b"), ("b", "a")], names=["z"])
    assert breadth_first_search(g["a"], g["z"]) is False


def test_large_ring_unreachable_goal_terminates_false():
    n = 500
    edges = [(i, (i + 1) % n) for i in range(n)]
    g = build(edges, names=["z"])
    assert breadth_first_search(g[0], g["z"]) is False
    assert breadth_first_search(g[0], g[n - 1]) is True


def test_start_in_cycle_goal_is_start_true():
    g = build([("a", "b"), ("b", "a")])
    assert breadth_first_search(g["a"], g["a"]) is True


def test_self_loop_does_not_reach_other_node():
    g = build([("a", "a")], names=["b"])
    assert breadth_first_search(g["a"], g["b"]) is False


def test_self_loop_goal_is_start():
    g = build([("a", "a")])
    assert breadth_first_search(g["a"], g["a"]) is True


# --- Disconnected and dead-end graphs --------------------------------------

def test_disconnected_components_unreachable():
    g = build([("a", "b"), ("c", "d")])
    assert breadth_first_search(g["a"], g["d"]) is False
    assert breadth_first_search(g["c"], g["b"]) is False


def test_isolated_start_no_successors_unreachable():
    g = build([], names=["a", "b"])
    assert breadth_first_search(g["a"], g["b"]) is False


def test_isolated_start_goal_is_start_true():
    g = build([], names=["a"])
    assert breadth_first_search(g["a"], g["a"]) is True


def test_dead_end_blocks_goal():
    g = build([("a", "b"), ("c", "d")])
    assert breadth_first_search(g["a"], g["d"]) is False


# --- Multi-edges and identity ----------------------------------------------

def test_duplicate_successor_edges_still_reach_goal():
    g = build([("a", "b"), ("a", "b"), ("a", "b")])
    assert breadth_first_search(g["a"], g["b"]) is True


def test_goal_identity_not_equality():
    g = build([("a", "b")])
    impostor = Node(value="b", successors=[])
    assert impostor.value == g["b"].value
    assert breadth_first_search(g["a"], impostor) is False


def test_goal_identity_not_equality_when_start_is_goal_copy():
    g = build([], names=["a"])
    copy_of_a = Node(value="a", successors=[])
    assert breadth_first_search(g["a"], copy_of_a) is False


def test_goal_outside_graph_is_unreachable():
    g = build([("a", "b"), ("b", "c")])
    outside = Node(value="x", successors=[])
    assert breadth_first_search(g["a"], outside) is False


# --- Behavior guarantees ---------------------------------------------------

@pytest.mark.parametrize(
    "start_name, goal_name, expected",
    [
        ("a", "a", True),
        ("a", "b", True),
        ("a", "c", True),
        ("a", "d", False),
        ("b", "a", True),   # b -> c -> a
        ("c", "a", True),   # c -> a directly
        ("d", "d", True),
        ("d", "a", False),
        ("a", "e", False),
    ],
)
def test_parametrized_reachability_table(start_name, goal_name, expected):
    g = build([("a", "b"), ("b", "c"), ("c", "a")], names=["d", "e"])
    result = breadth_first_search(g[start_name], g[goal_name])
    assert result is expected


def test_result_is_exact_bool_type():
    g = build([("a", "b")])
    assert type(breadth_first_search(g["a"], g["b"])) is bool
    assert type(breadth_first_search(g["b"], g["a"])) is bool


def test_does_not_mutate_graph():
    g = build([("a", "b"), ("b", "c"), ("c", "a"), ("a", "d")], names=["e"])
    before = {name: list(node.successors) for name, node in g.items()}
    breadth_first_search(g["a"], g["e"])
    breadth_first_search(g["c"], g["d"])
    after = {name: list(node.successors) for name, node in g.items()}
    assert before == after


def test_repeated_calls_are_independent():
    g = build([("a", "b")], names=["c"])
    first = breadth_first_search(g["a"], g["c"])
    second = breadth_first_search(g["a"], g["c"])
    third = breadth_first_search(g["a"], g["b"])
    assert first is False
    assert second is False
    assert third is True


# --- Error conditions ------------------------------------------------------

def test_start_without_successors_attribute_raises():
    g = build([], names=["b"])
    with pytest.raises(AttributeError):
        breadth_first_search(object(), g["b"])


def test_successor_without_successors_attribute_raises():
    bad = object()
    start = Node(value="a", successors=[bad])
    goal = Node(value="z", successors=[])
    with pytest.raises(AttributeError):
        breadth_first_search(start, goal)

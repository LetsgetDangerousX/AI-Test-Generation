import pytest

from depth_first_search import depth_first_search
from node import Node


def new_node(name=None):
    """Create a fresh Node with its own (non-shared) list attributes."""
    return Node(
        value=name,
        successor=None,
        successors=[],
        predecessors=[],
        incoming_nodes=[],
        outgoing_nodes=[],
    )


def build_graph(names, edges):
    """Build a directed graph. Returns dict name -> Node."""
    nodes = {name: new_node(name) for name in names}
    for src, dst in edges:
        nodes[src].successors.append(nodes[dst])
    return nodes


def build_chain(length):
    """Return list of nodes n0 -> n1 -> ... -> n(length-1)."""
    nodes = [new_node(i) for i in range(length)]
    for i in range(length - 1):
        nodes[i].successors.append(nodes[i + 1])
    return nodes


class EqualityNode:
    """Node whose __eq__ claims every instance is equal.

    Used to verify the search relies on identity (`is`) for the goal test,
    not on equality (`==`).
    """

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __eq__(self, other):
        return True

    __hash__ = object.__hash__


# ---------------------------------------------------------------------------
# Start node is the goal / trivial cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_with_no_successors_returns_true():
    a = new_node("a")
    assert depth_first_search(a, a) is True


def test_start_equals_goal_with_successors_returns_true():
    a = new_node("a")
    b = new_node("b")
    a.successors.append(b)
    assert depth_first_search(a, a) is True


def test_isolated_start_different_from_goal_returns_false():
    a = new_node("a")
    b = new_node("b")
    assert depth_first_search(a, b) is False


def test_start_with_no_successors_cannot_reach_other_goal():
    graph = build_graph(["a", "b"], [])
    assert depth_first_search(graph["a"], graph["b"]) is False


def test_none_start_and_none_goal_returns_true():
    assert depth_first_search(None, None) is True


def test_none_start_with_node_goal_raises_attribute_error():
    goal = new_node("goal")
    with pytest.raises(AttributeError):
        depth_first_search(None, goal)


# ---------------------------------------------------------------------------
# Direct and multi-hop reachability
# ---------------------------------------------------------------------------

def test_direct_successor_is_reachable():
    graph = build_graph(["a", "b"], [("a", "b")])
    assert depth_first_search(graph["a"], graph["b"]) is True


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10, 25])
def test_goal_at_end_of_chain_is_reachable(length):
    chain = build_chain(length)
    assert depth_first_search(chain[0], chain[-1]) is True


@pytest.mark.parametrize("length", [2, 3, 4, 5, 10, 25])
def test_goal_before_start_in_chain_is_unreachable(length):
    chain = build_chain(length)
    assert depth_first_search(chain[-1], chain[0]) is False


@pytest.mark.parametrize("middle", [1, 2, 3, 4])
def test_goal_in_middle_of_chain_is_reachable(middle):
    chain = build_chain(6)
    assert depth_first_search(chain[0], chain[middle]) is True


def test_long_chain_of_200_nodes_is_reachable():
    # Kept below the default recursion limit, since the search recurses per hop.
    chain = build_chain(200)
    assert depth_first_search(chain[0], chain[-1]) is True


def test_long_chain_broken_in_middle_is_unreachable():
    chain = build_chain(200)
    chain[100].successors = []
    assert depth_first_search(chain[0], chain[-1]) is False


# ---------------------------------------------------------------------------
# Directed edge semantics
# ---------------------------------------------------------------------------

def test_edge_is_not_traversable_in_reverse():
    graph = build_graph(["a", "b"], [("a", "b")])
    assert depth_first_search(graph["b"], graph["a"]) is False


def test_reverse_edges_do_not_create_reachability():
    graph = build_graph(
        ["a", "b", "c"],
        [("a", "b"), ("c", "b")],
    )
    assert depth_first_search(graph["a"], graph["c"]) is False
    assert depth_first_search(graph["c"], graph["b"]) is True
    assert depth_first_search(graph["b"], graph["c"]) is False


def test_predecessors_attribute_is_ignored():
    a = new_node("a")
    b = new_node("b")
    b.predecessors.append(a)
    # Only successors define traversal, so a is not reachable from b.
    assert depth_first_search(b, a) is False


# ---------------------------------------------------------------------------
# Cycles and self-loops (termination)
# ---------------------------------------------------------------------------

def test_self_loop_with_unreachable_goal_terminates_false():
    graph = build_graph(["a", "b"], [("a", "a")])
    assert depth_first_search(graph["a"], graph["b"]) is False


def test_self_loop_on_start_with_goal_successor_returns_true():
    graph = build_graph(["a", "b"], [("a", "a"), ("a", "b")])
    assert depth_first_search(graph["a"], graph["b"]) is True


def test_three_cycle_finds_goal_on_cycle():
    graph = build_graph(
        ["a", "b", "c"],
        [("a", "b"), ("b", "c"), ("c", "a")],
    )
    assert depth_first_search(graph["a"], graph["c"]) is True
    assert depth_first_search(graph["b"], graph["a"]) is True


def test_cycle_with_unreachable_goal_terminates_false():
    graph = build_graph(
        ["a", "b", "c", "d"],
        [("a", "b"), ("b", "c"), ("c", "a")],
    )
    assert depth_first_search(graph["a"], graph["d"]) is False


def test_two_node_mutual_cycle_terminates_false():
    graph = build_graph(["a", "b", "x"], [("a", "b"), ("b", "a")])
    assert depth_first_search(graph["a"], graph["x"]) is False


def test_cycle_leading_out_to_goal_returns_true():
    graph = build_graph(
        ["a", "b", "c", "g"],
        [("a", "b"), ("b", "a"), ("b", "c"), ("c", "g")],
    )
    assert depth_first_search(graph["a"], graph["g"]) is True


# ---------------------------------------------------------------------------
# Branching, backtracking, and search completeness
# ---------------------------------------------------------------------------

def test_diamond_graph_reaches_sink():
    graph = build_graph(
        ["a", "b", "c", "d"],
        [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
    )
    assert depth_first_search(graph["a"], graph["d"]) is True


def test_diamond_graph_reaches_intermediate_nodes():
    graph = build_graph(
        ["a", "b", "c", "d"],
        [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
    )
    assert depth_first_search(graph["a"], graph["b"]) is True
    assert depth_first_search(graph["a"], graph["c"]) is True


def test_goal_is_second_successor_of_start():
    graph = build_graph(
        ["a", "b", "g"],
        [("a", "b"), ("a", "g")],
    )
    assert depth_first_search(graph["a"], graph["g"]) is True


def test_backtracks_past_dead_end_first_branch():
    # The first successor is a dead end; the search must backtrack.
    graph = build_graph(
        ["a", "dead", "mid", "g"],
        [("a", "dead"), ("a", "mid"), ("mid", "g")],
    )
    assert depth_first_search(graph["a"], graph["g"]) is True


def test_goal_behind_dead_end_branch_only_when_unreachable():
    graph = build_graph(
        ["a", "dead", "mid", "g"],
        [("a", "dead"), ("a", "mid")],
    )
    assert depth_first_search(graph["a"], graph["g"]) is False


def test_deep_first_branch_dead_end_then_second_branch_hits_goal():
    graph = build_graph(
        ["a", "b1", "b2", "b3", "c1", "g"],
        [("a", "b1"), ("b1", "b2"), ("b2", "b3"), ("a", "c1"), ("c1", "g")],
    )
    assert depth_first_search(graph["a"], graph["g"]) is True


def test_goal_reachable_only_through_last_of_many_branches():
    names = ["a"] + [f"x{i}" for i in range(20)] + ["g"]
    edges = [("a", f"x{i}") for i in range(20)] + [("x19", "g")]
    graph = build_graph(names, edges)
    assert depth_first_search(graph["a"], graph["g"]) is True


def test_wide_fanout_without_goal_returns_false():
    names = ["a"] + [f"x{i}" for i in range(50)] + ["g"]
    edges = [("a", f"x{i}") for i in range(50)]
    graph = build_graph(names, edges)
    assert depth_first_search(graph["a"], graph["g"]) is False


def test_duplicate_successor_entries_do_not_change_result():
    graph = build_graph(["a", "b"], [("a", "b"), ("a", "b"), ("a", "b")])
    assert depth_first_search(graph["a"], graph["b"]) is True


def test_duplicate_successors_with_unreachable_goal_returns_false():
    graph = build_graph(["a", "b", "g"], [("a", "b"), ("a", "b")])
    assert depth_first_search(graph["a"], graph["g"]) is False


def test_disconnected_components_do_not_leak_reachability():
    graph = build_graph(
        ["a", "b", "c", "d"],
        [("a", "b"), ("c", "d")],
    )
    assert depth_first_search(graph["a"], graph["d"]) is False
    assert depth_first_search(graph["c"], graph["d"]) is True


def test_large_dag_layers_reaches_last_layer():
    layers = [[f"n{l}_{i}" for i in range(3)] for l in range(10)]
    names = [name for layer in layers for name in layer] + ["g"]
    edges = []
    for l in range(len(layers) - 1):
        for src in layers[l]:
            for dst in layers[l + 1]:
                edges.append((src, dst))
    for src in layers[-1]:
        edges.append((src, "g"))
    graph = build_graph(names, edges)
    assert depth_first_search(graph["n0_0"], graph["g"]) is True


# ---------------------------------------------------------------------------
# Identity semantics of the goal check
# ---------------------------------------------------------------------------

def test_equal_but_not_identical_start_is_not_goal():
    start = EqualityNode("start")
    goal = EqualityNode("goal")
    assert depth_first_search(start, goal) is False


def test_equal_but_not_identical_successor_is_not_goal():
    start = EqualityNode("start")
    decoy = EqualityNode("decoy")
    goal = EqualityNode("goal")
    start.successors.append(decoy)
    assert depth_first_search(start, goal) is False


def test_identical_goal_found_among_equal_looking_nodes():
    start = EqualityNode("start")
    decoy = EqualityNode("decoy")
    goal = EqualityNode("goal")
    start.successors.extend([decoy, goal])
    assert depth_first_search(start, goal) is True


# ---------------------------------------------------------------------------
# Return type and state isolation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("expected", [True, False])
def test_return_value_is_exact_bool(expected):
    a = new_node("a")
    b = new_node("b")
    if expected:
        a.successors.append(b)
    result = depth_first_search(a, b)
    assert type(result) is bool
    assert result is expected


def test_repeated_calls_on_same_graph_give_same_result():
    graph = build_graph(
        ["a", "b", "c", "g"],
        [("a", "b"), ("b", "a"), ("b", "c")],
    )
    first = depth_first_search(graph["a"], graph["c"])
    second = depth_first_search(graph["a"], graph["c"])
    assert first is True
    assert second is True
    assert depth_first_search(graph["a"], graph["g"]) is False
    assert depth_first_search(graph["a"], graph["g"]) is False


def test_search_does_not_mutate_graph_structure():
    graph = build_graph(
        ["a", "b", "c"],
        [("a", "b"), ("b", "c"), ("c", "a")],
    )
    before = {name: [id(s) for s in n.successors] for name, n in graph.items()}
    depth_first_search(graph["a"], graph["c"])
    depth_first_search(graph["a"], graph["x"] if "x" in graph else new_node("x"))
    after = {name: [id(s) for s in n.successors] for name, n in graph.items()}
    assert before == after


def test_search_from_different_starts_is_independent():
    graph = build_graph(
        ["a", "b", "c"],
        [("a", "b"), ("b", "c")],
    )
    assert depth_first_search(graph["a"], graph["c"]) is True
    assert depth_first_search(graph["c"], graph["a"]) is False
    assert depth_first_search(graph["b"], graph["c"]) is True


# ---------------------------------------------------------------------------
# Parametrized graph shapes with exact expected results
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "names, edges, start, goal, expected",
    [
        (["a"], [], "a", "a", True),
        (["a", "b"], [], "a", "b", False),
        (["a", "b"], [("a", "b")], "a", "b", True),
        (["a", "b"], [("b", "a")], "a", "b", False),
        (["a", "b", "c"], [("a", "b"), ("b", "c")], "a", "c", True),
        (["a", "b", "c"], [("a", "b"), ("b", "c")], "c", "a", False),
        (["a", "b"], [("a", "a")], "a", "b", False),
        (["a", "b"], [("a", "a"), ("a", "b")], "a", "b", True),
        (["a", "b", "c"], [("a", "b"), ("b", "a")], "a", "c", False),
        (["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "b")], "a", "c", True),
        (["a", "b", "c", "d"], [("a", "b"), ("a", "c")], "a", "d", False),
        (["a", "b", "c", "d"], [("a", "b"), ("b", "d")], "a", "d", True),
    ],
)
def test_parametrized_graph_reachability(names, edges, start, goal, expected):
    graph = build_graph(names, edges)
    assert depth_first_search(graph[start], graph[goal]) is expected

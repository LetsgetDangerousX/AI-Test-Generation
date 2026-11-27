import pytest

from breadth_first_search import breadth_first_search


class GNode:
    """Minimal digraph node. Each instance gets its own successors list.

    Note: the helper module's Node uses mutable default arguments
    (successors=[]), which would share one list across instances, so this
    test file builds its own nodes to keep graphs isolated.
    """

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __repr__(self):
        return f"GNode({self.name!r})"


def build(adjacency):
    """Build a digraph from {name: [successor names]}. Returns {name: GNode}."""
    names = set(adjacency)
    for targets in adjacency.values():
        names.update(targets)
    nodes = {name: GNode(name) for name in sorted(names)}
    for name, targets in adjacency.items():
        nodes[name].successors = [nodes[t] for t in targets]
    return nodes


# ---------------------------------------------------------------------------
# Trivial cases
# ---------------------------------------------------------------------------

def test_start_is_goal_returns_true():
    n = GNode("a")
    assert breadth_first_search(n, n) is True


def test_start_is_goal_with_successors_returns_true():
    g = build({"a": ["b"], "b": []})
    assert breadth_first_search(g["a"], g["a"]) is True


def test_start_without_successors_cannot_reach_other_node():
    g = build({"a": [], "b": []})
    assert breadth_first_search(g["a"], g["b"]) is False


def test_direct_successor_is_reachable():
    g = build({"a": ["b"], "b": []})
    assert breadth_first_search(g["a"], g["b"]) is True


def test_result_is_bool_type():
    g = build({"a": ["b"], "b": []})
    result = breadth_first_search(g["a"], g["b"])
    assert type(result) is bool


# ---------------------------------------------------------------------------
# Reachability on small directed graphs
# ---------------------------------------------------------------------------

CHAIN = {"a": ["b"], "b": ["c"], "c": ["d"], "d": []}


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        ("a", "a", True),
        ("a", "b", True),
        ("a", "c", True),
        ("a", "d", True),
        ("b", "d", True),
        ("d", "a", False),
        ("c", "a", False),
        ("b", "a", False),
        ("d", "d", True),
    ],
)
def test_chain_reachability_is_directed(start, goal, expected):
    g = build(CHAIN)
    assert breadth_first_search(g[start], g[goal]) is expected


def test_disconnected_goal_is_unreachable():
    g = build({"a": ["b"], "b": [], "c": []})
    assert breadth_first_search(g["a"], g["c"]) is False


def test_two_disjoint_components_do_not_cross():
    g = build({"a": ["b"], "b": [], "x": ["y"], "y": []})
    assert breadth_first_search(g["a"], g["y"]) is False
    assert breadth_first_search(g["x"], g["b"]) is False
    assert breadth_first_search(g["x"], g["y"]) is True


def test_goal_reached_through_diamond():
    g = build({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []})
    assert breadth_first_search(g["a"], g["d"]) is True


def test_diamond_reverse_and_sideways_unreachable():
    g = build({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []})
    assert breadth_first_search(g["d"], g["a"]) is False
    assert breadth_first_search(g["b"], g["c"]) is False


def test_goal_behind_second_branch_is_found():
    # The first branch dead-ends; the goal lies deeper on the second branch.
    g = build({
        "a": ["b", "c"],
        "b": [],
        "c": ["d"],
        "d": ["e"],
        "e": [],
    })
    assert breadth_first_search(g["a"], g["e"]) is True


def test_goal_at_shallow_depth_on_one_branch_and_deep_on_another():
    g = build({
        "a": ["shallow", "x"],
        "shallow": [],
        "x": ["y"],
        "y": ["z"],
        "z": [],
    })
    assert breadth_first_search(g["a"], g["shallow"]) is True
    assert breadth_first_search(g["a"], g["z"]) is True


def test_duplicate_successor_entries_do_not_break_search():
    g = build({"a": ["b", "b", "b"], "b": ["c", "c"], "c": []})
    assert breadth_first_search(g["a"], g["c"]) is True


def test_multiple_paths_to_same_goal():
    g = build({
        "a": ["b", "c"],
        "b": ["d", "e"],
        "c": ["e"],
        "d": ["f"],
        "e": ["f"],
        "f": [],
    })
    assert breadth_first_search(g["a"], g["f"]) is True


# ---------------------------------------------------------------------------
# Cycles and self-loops (search must terminate and be correct)
# ---------------------------------------------------------------------------

def test_two_cycle_unrelated_goal_terminates_false():
    g = build({"a": ["b"], "b": ["a"], "c": []})
    assert breadth_first_search(g["a"], g["c"]) is False


@pytest.mark.parametrize("start, goal, expected", [
    ("a", "b", True),
    ("b", "a", True),
    ("a", "a", True),
])
def test_two_cycle_members_reach_each_other(start, goal, expected):
    g = build({"a": ["b"], "b": ["a"]})
    assert breadth_first_search(g[start], g[goal]) is expected


def test_goal_reachable_past_cycle():
    g = build({"a": ["b"], "b": ["a", "c"], "c": []})
    assert breadth_first_search(g["a"], g["c"]) is True


def test_self_loop_start_does_not_reach_unrelated_node():
    g = build({"a": ["a"], "b": []})
    assert breadth_first_search(g["a"], g["b"]) is False


def test_self_loop_start_reaches_self():
    g = build({"a": ["a"]})
    assert breadth_first_search(g["a"], g["a"]) is True


def test_larger_cycle_with_exit_to_goal():
    adjacency = {f"n{i}": [f"n{(i + 1) % 6}"] for i in range(6)}
    adjacency["n3"] = ["n0", "goal"]
    adjacency["goal"] = []
    g = build(adjacency)
    assert breadth_first_search(g["n0"], g["goal"]) is True


def test_larger_cycle_without_exit_terminates_false():
    adjacency = {f"n{i}": [f"n{(i + 1) % 6}"] for i in range(6)}
    adjacency["outside"] = []
    g = build(adjacency)
    assert breadth_first_search(g["n0"], g["outside"]) is False


# ---------------------------------------------------------------------------
# Boundary and scale
# ---------------------------------------------------------------------------

def test_deep_chain_reaches_far_end():
    n = 2000
    adjacency = {f"n{i}": [f"n{i + 1}"] for i in range(n - 1)}
    adjacency[f"n{n - 1}"] = []
    g = build(adjacency)
    assert breadth_first_search(g["n0"], g[f"n{n - 1}"]) is True


def test_deep_chain_reverse_direction_is_false():
    n = 2000
    adjacency = {f"n{i}": [f"n{i + 1}"] for i in range(n - 1)}
    adjacency[f"n{n - 1}"] = []
    g = build(adjacency)
    assert breadth_first_search(g[f"n{n - 1}"], g["n0"]) is False


def test_wide_fanout_finds_last_leaf():
    root = GNode("root")
    leaves = [GNode(f"leaf{i}") for i in range(1000)]
    root.successors = list(leaves)
    assert breadth_first_search(root, leaves[-1]) is True


def test_wide_fanout_missing_goal_is_false():
    root = GNode("root")
    leaves = [GNode(f"leaf{i}") for i in range(1000)]
    root.successors = list(leaves)
    outsider = GNode("outsider")
    assert breadth_first_search(root, outsider) is False


# ---------------------------------------------------------------------------
# Identity and state
# ---------------------------------------------------------------------------

def test_goal_matched_by_identity_not_by_name():
    # Two distinct nodes with the same name: only the identical object counts.
    real = GNode("target")
    impostor = GNode("target")
    start = GNode("start")
    start.successors = [real]
    assert breadth_first_search(start, real) is True
    assert breadth_first_search(start, impostor) is False


def test_search_does_not_mutate_graph():
    g = build({"a": ["b", "c"], "b": ["d"], "c": ["d", "a"], "d": []})
    before = {name: list(node.successors) for name, node in g.items()}
    breadth_first_search(g["a"], g["d"])
    breadth_first_search(g["d"], g["a"])
    after = {name: list(node.successors) for name, node in g.items()}
    assert before == after


def test_repeated_calls_give_same_result():
    g = build(CHAIN)
    first = breadth_first_search(g["a"], g["d"])
    second = breadth_first_search(g["a"], g["d"])
    assert first is True and second is True
    assert breadth_first_search(g["d"], g["a"]) is False
    assert breadth_first_search(g["d"], g["a"]) is False


def test_goal_not_a_node_returns_false():
    g = build({"a": ["b"], "b": []})
    assert breadth_first_search(g["a"], "b") is False


def test_goal_none_unreachable_returns_false():
    g = build({"a": ["b"], "b": []})
    assert breadth_first_search(g["a"], None) is False


def test_start_none_and_goal_none_returns_true():
    assert breadth_first_search(None, None) is True


def test_start_none_with_node_goal_raises_attribute_error():
    # No input validation exists: a None start has no .successors attribute.
    g = build({"a": []})
    with pytest.raises(AttributeError):
        breadth_first_search(None, g["a"])

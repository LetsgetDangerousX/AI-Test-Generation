import pytest

from node import Node
from depth_first_search import depth_first_search


def build(adjacency):
    """Build Node objects from {name: [successor names]}. Every target must be a key."""
    nodes = {name: Node(value=name, successors=[]) for name in adjacency}
    for name, targets in adjacency.items():
        nodes[name].successors = [nodes[t] for t in targets]
    return nodes


# ---------- Normal and edge cases on small graphs ----------

@pytest.mark.parametrize(
    "adjacency, start, goal, expected",
    [
        # start is goal
        ({"a": []}, "a", "a", True),
        # direct edge, forward
        ({"a": ["b"], "b": []}, "a", "b", True),
        # direct edge, reversed direction is not reachable (directed graph)
        ({"a": ["b"], "b": []}, "b", "a", False),
        # chain
        ({"a": ["b"], "b": ["c"], "c": []}, "a", "c", True),
        # goal absent from the component of start
        ({"a": ["b", "c"], "b": [], "c": [], "d": []}, "a", "d", False),
        # cycle that does not contain goal
        ({"a": ["b"], "b": ["a"], "c": []}, "a", "c", False),
        # cycle that leads to goal
        ({"a": ["b"], "b": ["c", "a"], "c": []}, "a", "c", True),
        # self-loop with unreachable goal
        ({"a": ["a"], "b": []}, "a", "b", False),
        # self-loop alongside a real edge to goal
        ({"a": ["a", "b"], "b": []}, "a", "b", True),
        # start is a sink
        ({"a": [], "b": ["a"]}, "a", "b", False),
        # duplicate successor entries
        ({"a": ["b", "b"], "b": []}, "a", "b", True),
        # dead-end branch explored first, goal via second branch (backtracking)
        (
            {"a": ["b", "c"], "b": ["d"], "d": [], "c": ["e"], "e": []},
            "a",
            "e",
            True,
        ),
        # diamond: two paths converge on goal
        ({"s": ["l", "r"], "l": ["t"], "r": ["t"], "t": []}, "s", "t", True),
        # goal reached through a node that was already visited by another path
        (
            {"s": ["a", "b"], "a": ["x"], "b": ["a"], "x": []},
            "s",
            "x",
            True,
        ),
        # disconnected components
        ({"a": ["b"], "b": [], "c": ["d"], "d": []}, "a", "d", False),
        # goal is the first successor
        ({"a": ["g", "b"], "b": [], "g": []}, "a", "g", True),
        # goal is the last successor
        ({"a": ["b", "g"], "b": [], "g": []}, "a", "g", True),
        # reachable only through a longer ring
        (
            {"r0": ["r1"], "r1": ["r2"], "r2": ["r3"], "r3": ["r4"], "r4": ["r0"]},
            "r0",
            "r3",
            True,
        ),
        # ring with an isolated goal
        (
            {"r0": ["r1"], "r1": ["r0"], "g": []},
            "r0",
            "g",
            False,
        ),
    ],
)
def test_reachability_on_small_graphs(adjacency, start, goal, expected):
    nodes = build(adjacency)
    result = depth_first_search(nodes[start], nodes[goal])
    assert result is expected


# ---------- Identity semantics ----------

def test_start_equal_to_goal_single_node():
    n = Node(value="only", successors=[])
    assert depth_first_search(n, n) is True


def test_goal_with_same_value_but_different_object_is_not_reached():
    start = Node(value=1, successors=[])
    impostor = Node(value=1, successors=[])
    goal = Node(value=2, successors=[])
    start.successors = [impostor]
    assert depth_first_search(start, goal) is False


def test_goal_with_same_value_is_reached_when_it_is_the_same_object():
    goal = Node(value=7, successors=[])
    start = Node(value=0, successors=[goal])
    assert depth_first_search(start, goal) is True


def test_different_node_objects_with_equal_values_are_distinct_starts():
    goal = Node(value="x", successors=[])
    twin = Node(value="x", successors=[])
    assert depth_first_search(twin, goal) is False


# ---------- Return type ----------

@pytest.mark.parametrize(
    "adjacency, start, goal",
    [
        ({"a": []}, "a", "a"),
        ({"a": ["b"], "b": []}, "a", "b"),
        ({"a": ["b"], "b": []}, "b", "a"),
    ],
)
def test_return_value_is_exact_bool(adjacency, start, goal):
    nodes = build(adjacency)
    result = depth_first_search(nodes[start], nodes[goal])
    assert type(result) is bool


# ---------- Repeated calls and state ----------

def test_repeated_calls_give_same_result():
    nodes = build({"a": ["b"], "b": ["c"], "c": [], "d": []})
    first = depth_first_search(nodes["a"], nodes["c"])
    second = depth_first_search(nodes["a"], nodes["c"])
    assert first is True
    assert second is True


def test_failed_search_does_not_poison_later_search():
    nodes = build({"a": ["b"], "b": [], "c": ["d"], "d": []})
    assert depth_first_search(nodes["a"], nodes["d"]) is False
    assert depth_first_search(nodes["c"], nodes["d"]) is True


def test_successful_search_does_not_poison_later_search():
    nodes = build({"a": ["b"], "b": [], "c": []})
    assert depth_first_search(nodes["a"], nodes["b"]) is True
    assert depth_first_search(nodes["a"], nodes["c"]) is False


def test_graph_is_not_mutated_by_search():
    adjacency = {"a": ["b", "c"], "b": ["a"], "c": ["d"], "d": []}
    nodes = build(adjacency)
    before = {name: [n.value for n in nodes[name].successors] for name in nodes}
    depth_first_search(nodes["a"], nodes["d"])
    after = {name: [n.value for n in nodes[name].successors] for name in nodes}
    assert after == before


def test_search_is_directional_from_goal_side():
    nodes = build({"a": ["b"], "b": ["c"], "c": []})
    assert depth_first_search(nodes["a"], nodes["c"]) is True
    assert depth_first_search(nodes["c"], nodes["a"]) is False


# ---------- Larger graphs and boundary sizes ----------

@pytest.mark.parametrize("length", [1, 2, 10, 150])
def test_long_forward_chain_reachable(length):
    names = [f"n{i}" for i in range(length + 1)]
    adjacency = {names[i]: [names[i + 1]] for i in range(length)}
    adjacency[names[length]] = []
    nodes = build(adjacency)
    assert depth_first_search(nodes[names[0]], nodes[names[length]]) is True


@pytest.mark.parametrize("length", [1, 2, 10, 150])
def test_long_forward_chain_unreachable_in_reverse(length):
    names = [f"n{i}" for i in range(length + 1)]
    adjacency = {names[i]: [names[i + 1]] for i in range(length)}
    adjacency[names[length]] = []
    nodes = build(adjacency)
    assert depth_first_search(nodes[names[length]], nodes[names[0]]) is False


def test_dense_cyclic_graph_with_unreachable_goal_terminates():
    size = 25
    names = [f"v{i}" for i in range(size)]
    adjacency = {name: [other for other in names if other != name] for name in names}
    adjacency["isolated"] = []
    nodes = build(adjacency)
    assert depth_first_search(nodes["v0"], nodes["isolated"]) is False


def test_dense_cyclic_graph_with_goal_at_far_end_is_reached():
    size = 25
    names = [f"v{i}" for i in range(size)]
    adjacency = {name: [other for other in names if other != name] for name in names}
    adjacency["goal"] = []
    adjacency["v24"].append("goal")
    nodes = build(adjacency)
    assert depth_first_search(nodes["v0"], nodes["goal"]) is True


def test_wide_fan_out_goal_last():
    width = 200
    names = [f"leaf{i}" for i in range(width)]
    adjacency = {"root": list(names) + ["goal"]}
    for name in names:
        adjacency[name] = []
    adjacency["goal"] = []
    nodes = build(adjacency)
    assert depth_first_search(nodes["root"], nodes["goal"]) is True


def test_wide_fan_out_goal_absent():
    width = 200
    names = [f"leaf{i}" for i in range(width)]
    adjacency = {"root": list(names)}
    for name in names:
        adjacency[name] = []
    adjacency["goal"] = []
    nodes = build(adjacency)
    assert depth_first_search(nodes["root"], nodes["goal"]) is False


# ---------- Error conditions ----------

def test_start_none_with_goal_node_raises_attribute_error():
    goal = Node(value="g", successors=[])
    with pytest.raises(AttributeError):
        depth_first_search(None, goal)


def test_start_node_without_successors_attribute_raises():
    class Bare:
        pass

    goal = Node(value="g", successors=[])
    with pytest.raises(AttributeError):
        depth_first_search(Bare(), goal)

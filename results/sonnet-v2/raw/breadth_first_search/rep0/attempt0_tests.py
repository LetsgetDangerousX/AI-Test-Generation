import pytest

from breadth_first_search import breadth_first_search
from node import Node

ACCESS_LIMIT = 500


class TrackingNode(Node):
    """Node that logs successor access and aborts runaway searches."""

    def __init__(self, name, log):
        self._log = log
        super().__init__(value=name, successors=[])

    @property
    def successors(self):
        self._log.append(self.value)
        if len(self._log) > ACCESS_LIMIT:
            raise RuntimeError("search does not terminate")
        return self._successors

    @successors.setter
    def successors(self, new_successors):
        self._successors = new_successors


class ValueEqualNode(Node):
    def __eq__(self, other):
        return isinstance(other, ValueEqualNode) and self.value == other.value

    def __hash__(self):
        return hash(self.value)


def build_graph(edges):
    log = []
    nodes = {}
    for name, targets in edges.items():
        nodes[name] = TrackingNode(name, log)
    for name, targets in edges.items():
        nodes[name].successors = [nodes[t] for t in targets]
    return nodes, log


def expansion_order(log):
    order = []
    for name in log:
        if not order or order[-1] != name:
            order.append(name)
    return order


def test_start_is_goal():
    node = Node("a", successors=[])
    assert breadth_first_search(node, node) is True


def test_start_is_goal_does_not_expand():
    nodes, log = build_graph({"a": ["b"], "b": []})
    assert breadth_first_search(nodes["a"], nodes["a"]) is True
    assert log == []


def test_single_node_unreachable_goal():
    start = Node("a", successors=[])
    goal = Node("b", successors=[])
    assert breadth_first_search(start, goal) is False


def test_direct_successor():
    goal = Node("b", successors=[])
    start = Node("a", successors=[goal])
    assert breadth_first_search(start, goal) is True


def test_edges_are_directed():
    goal = Node("b", successors=[])
    start = Node("a", successors=[goal])
    assert breadth_first_search(goal, start) is False


def test_predecessors_are_ignored():
    goal = Node("b", successors=[])
    start = Node("a", successors=[], predecessors=[goal])
    assert breadth_first_search(start, goal) is False


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        ("a", "b", True),
        ("a", "c", True),
        ("a", "d", True),
        ("a", "e", True),
        ("b", "e", True),
        ("c", "e", True),
        ("b", "c", False),
        ("e", "a", False),
        ("d", "b", False),
        ("a", "z", False),
        ("z", "a", False),
        ("z", "z", True),
    ],
)
def test_reachability_in_dag(start, goal, expected):
    nodes, _ = build_graph(
        {
            "a": ["b", "c"],
            "b": ["d"],
            "c": ["d"],
            "d": ["e"],
            "e": [],
            "z": [],
        }
    )
    assert breadth_first_search(nodes[start], nodes[goal]) is expected


@pytest.mark.parametrize("position", [0, 1, 2, 3])
def test_goal_at_any_successor_position(position):
    children = [Node(i, successors=[]) for i in range(4)]
    start = Node("s", successors=children)
    assert breadth_first_search(start, children[position]) is True


def test_goal_only_reachable_through_last_branch():
    goal = Node("g", successors=[])
    first = Node("x", successors=[])
    last = Node("y", successors=[goal])
    start = Node("s", successors=[first, last])
    assert breadth_first_search(start, goal) is True


def test_self_loop_terminates():
    nodes, _ = build_graph({"a": ["a"], "z": []})
    assert breadth_first_search(nodes["a"], nodes["z"]) is False


def test_cycle_back_to_start_terminates():
    nodes, log = build_graph({"a": ["b"], "b": ["c"], "c": ["a"], "z": []})
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == ["a", "b", "c"]


def test_cycle_not_including_start_terminates():
    nodes, log = build_graph({"a": ["b"], "b": ["c"], "c": ["b"], "z": []})
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == ["a", "b", "c"]


def test_goal_found_past_cycle():
    nodes, _ = build_graph({"a": ["b"], "b": ["a", "c"], "c": []})
    assert breadth_first_search(nodes["a"], nodes["c"]) is True


def test_fully_connected_graph_expands_each_node_once():
    names = ["a", "b", "c", "d"]
    edges = {name: list(names) for name in names}
    edges["z"] = []
    nodes, log = build_graph(edges)
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == names


def test_nodes_expanded_in_breadth_first_order():
    nodes, log = build_graph(
        {
            "a": ["b", "c"],
            "b": ["d", "e"],
            "c": ["f"],
            "d": ["g"],
            "e": [],
            "f": [],
            "g": [],
            "z": [],
        }
    )
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == ["a", "b", "c", "d", "e", "f", "g"]


def test_search_stops_once_goal_is_dequeued():
    nodes, log = build_graph(
        {"a": ["b", "c"], "b": ["d"], "c": ["e"], "d": [], "e": []}
    )
    assert breadth_first_search(nodes["a"], nodes["c"]) is True
    assert expansion_order(log) == ["a", "b"]


def test_shallow_goal_found_beside_very_long_branch():
    names = [f"n{i}" for i in range(1000)]
    edges = {name: [nxt] for name, nxt in zip(names, names[1:])}
    edges[names[-1]] = []
    edges["s"] = ["n0", "g"]
    edges["g"] = []
    nodes, log = build_graph(edges)
    assert breadth_first_search(nodes["s"], nodes["g"]) is True
    assert expansion_order(log) == ["s", "n0"]


def test_duplicate_successors():
    goal = Node("g", successors=[])
    middle = Node("m", successors=[goal])
    start = Node("s", successors=[middle, middle])
    assert breadth_first_search(start, goal) is True


def test_long_chain_does_not_hit_recursion_limit():
    goal = Node(0, successors=[])
    head = goal
    for i in range(1, 10000):
        head = Node(i, successors=[head])
    assert breadth_first_search(head, goal) is True


def test_goal_is_matched_by_identity_not_equality():
    reachable = ValueEqualNode("same", successors=[])
    lookalike = ValueEqualNode("same", successors=[])
    start = ValueEqualNode("start", successors=[reachable])
    assert breadth_first_search(start, lookalike) is False


def test_equal_start_and_goal_that_are_distinct_objects():
    start = ValueEqualNode("same", successors=[])
    goal = ValueEqualNode("same", successors=[])
    assert breadth_first_search(start, goal) is False


def test_none_goal_is_unreachable():
    start = Node("a", successors=[])
    assert breadth_first_search(start, None) is False


def test_repeated_calls_do_not_share_state():
    goal = Node("g", successors=[])
    start = Node("s", successors=[goal])
    assert breadth_first_search(start, goal) is True
    assert breadth_first_search(start, goal) is True


def test_graph_is_not_mutated():
    goal = Node("g", successors=[])
    other = Node("o", successors=[])
    successors = [other, goal]
    start = Node("s", successors=successors)
    breadth_first_search(start, goal)
    assert start.successors is successors
    assert successors == [other, goal]
    assert goal.successors == []
    assert other.successors == []


def test_start_without_successors_attribute_raises():
    with pytest.raises(AttributeError):
        breadth_first_search(object(), Node("g", successors=[]))


def test_unhashable_start_raises():
    with pytest.raises(TypeError):
        breadth_first_search([], Node("g", successors=[]))

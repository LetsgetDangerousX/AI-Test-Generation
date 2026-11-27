import pytest

from breadth_first_search import breadth_first_search
from node import Node

ACCESS_LIMIT = 500


class TrackedNode(Node):
    """Node that logs successor reads and aborts runaway traversals."""

    def __init__(self, name, log):
        self._log = log
        super().__init__(name, successors=[])

    @property
    def successors(self):
        self._log.append(self.value)
        if len(self._log) > ACCESS_LIMIT:
            raise AssertionError("traversal does not terminate")
        return self._successors

    @successors.setter
    def successors(self, value):
        self._successors = value


class EqualNode(Node):
    def __eq__(self, other):
        return isinstance(other, EqualNode) and self.value == other.value

    def __hash__(self):
        return hash(self.value)


def build(edges):
    log = []
    nodes = {name: TrackedNode(name, log) for name in edges}
    for name, targets in edges.items():
        nodes[name].successors = [nodes[t] for t in targets]
    return nodes, log


def expansion_order(log):
    """Collapse consecutive reads of the same node into one expansion."""
    return [name for i, name in enumerate(log) if i == 0 or log[i - 1] != name]


def test_start_is_goal_without_successors():
    node = Node("a", successors=[])
    assert breadth_first_search(node, node) is True


def test_start_is_goal_does_not_expand():
    nodes, log = build({"s": ["a"], "a": []})
    assert breadth_first_search(nodes["s"], nodes["s"]) is True
    assert log == []


def test_isolated_nodes_unreachable():
    start = Node("a", successors=[])
    goal = Node("b", successors=[])
    assert breadth_first_search(start, goal) is False


def test_direct_successor_reachable():
    goal = Node("b", successors=[])
    start = Node("a", successors=[goal])
    assert breadth_first_search(start, goal) is True


def test_edges_are_directed():
    goal = Node("b", successors=[])
    start = Node("a", successors=[goal])
    assert breadth_first_search(goal, start) is False


@pytest.mark.parametrize("goal", ["a", "b", "c", "d", "e", "f"])
def test_every_node_in_tree_reachable(goal):
    nodes, _ = build({
        "s": ["a", "b", "c"],
        "a": ["d"],
        "b": ["e"],
        "c": ["f"],
        "d": [],
        "e": [],
        "f": [],
    })
    assert breadth_first_search(nodes["s"], nodes[goal]) is True


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        ("a", "d", True),
        ("b", "d", True),
        ("d", "a", False),
        ("c", "b", False),
        ("a", "x", False),
        ("x", "a", False),
        ("x", "x", True),
    ],
)
def test_reachability_table(start, goal, expected):
    nodes, _ = build({
        "a": ["b", "c"],
        "b": ["d"],
        "c": ["d"],
        "d": [],
        "x": [],
    })
    assert breadth_first_search(nodes[start], nodes[goal]) is expected


def test_goal_reachable_only_through_last_successor():
    nodes, _ = build({
        "s": ["a", "b", "c"],
        "a": [],
        "b": [],
        "c": ["g"],
        "g": [],
    })
    assert breadth_first_search(nodes["s"], nodes["g"]) is True


def test_self_loop_unreachable_goal_terminates():
    nodes, log = build({"s": ["s"], "g": []})
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s"]


def test_cycle_unreachable_goal_terminates():
    nodes, log = build({"s": ["a"], "a": ["b"], "b": ["s"], "g": []})
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s", "a", "b"]


def test_cycle_not_through_start_terminates():
    nodes, log = build({"s": ["a"], "a": ["b"], "b": ["a"], "g": []})
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s", "a", "b"]


def test_goal_reachable_past_cycle():
    nodes, _ = build({"s": ["a"], "a": ["s", "a", "g"], "g": []})
    assert breadth_first_search(nodes["s"], nodes["g"]) is True


def test_start_is_not_expanded_again():
    nodes, log = build({"s": ["a", "s"], "a": [], "g": []})
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s", "a"]


def test_shared_successor_expanded_once():
    nodes, log = build({
        "s": ["a", "b"],
        "a": ["c"],
        "b": ["c"],
        "c": ["d"],
        "d": [],
        "g": [],
    })
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s", "a", "b", "c", "d"]


def test_nodes_expanded_in_breadth_first_order():
    nodes, log = build({
        "s": ["a", "b"],
        "a": ["c", "d"],
        "b": ["e"],
        "c": ["f"],
        "d": [],
        "e": [],
        "f": [],
        "g": [],
    })
    assert breadth_first_search(nodes["s"], nodes["g"]) is False
    assert expansion_order(log) == ["s", "a", "b", "c", "d", "e", "f"]


def test_search_stops_when_goal_dequeued():
    nodes, log = build({
        "s": ["a", "g", "b"],
        "a": ["c"],
        "g": ["d"],
        "b": [],
        "c": [],
        "d": [],
    })
    assert breadth_first_search(nodes["s"], nodes["g"]) is True
    assert expansion_order(log) == ["s", "a"]


def test_shallow_goal_found_before_exploring_deep_branch():
    nodes, log = build({
        "s": ["a", "b"],
        "a": ["c"],
        "b": ["g"],
        "c": ["d"],
        "d": ["e"],
        "e": [],
        "g": [],
    })
    assert breadth_first_search(nodes["s"], nodes["g"]) is True
    assert expansion_order(log) == ["s", "a", "b", "c"]


@pytest.mark.parametrize("successors", [[], (), set()])
def test_empty_successor_containers(successors):
    start = Node("s", successors=successors)
    goal = Node("g", successors=[])
    assert breadth_first_search(start, goal) is False


@pytest.mark.parametrize("container", [list, tuple, set])
def test_successor_container_types(container):
    goal = Node("g", successors=[])
    start = Node("s", successors=container([goal]))
    assert breadth_first_search(start, goal) is True


def test_duplicate_successors():
    goal = Node("g", successors=[])
    middle = Node("m", successors=[goal, goal])
    start = Node("s", successors=[middle, middle])
    assert breadth_first_search(start, goal) is True


def test_equal_but_distinct_start_is_not_goal():
    start = EqualNode("same", successors=[])
    goal = EqualNode("same", successors=[])
    assert breadth_first_search(start, goal) is False


def test_nodes_with_same_value_are_distinct():
    start = Node("same", successors=[])
    goal = Node("same", successors=[])
    assert breadth_first_search(start, goal) is False


def test_long_chain_reachable_without_recursion_limit():
    goal = Node(0, successors=[])
    head = goal
    for value in range(1, 5000):
        head = Node(value, successors=[head])
    assert breadth_first_search(head, goal) is True
    assert breadth_first_search(goal, head) is False


def test_none_goal_is_unreachable():
    start = Node("s", successors=[])
    assert breadth_first_search(start, None) is False


@pytest.mark.parametrize("bad_start", [None, 42, object()])
def test_start_without_successors_attribute_raises(bad_start):
    goal = Node("g", successors=[])
    with pytest.raises(AttributeError):
        breadth_first_search(bad_start, goal)


def test_non_iterable_successors_raises():
    start = Node("s", successors=None)
    goal = Node("g", successors=[])
    with pytest.raises(TypeError):
        breadth_first_search(start, goal)

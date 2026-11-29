import pytest

from breadth_first_search import breadth_first_search
from node import Node


class TrackingNode(Node):
    """Node that logs successor reads and aborts runaway traversals."""

    def __init__(self, value, log, limit=20000):
        self._log = log
        self._limit = limit
        super().__init__(value, successors=[])

    @property
    def successors(self):
        self._log.append(self.value)
        if len(self._log) > self._limit:
            raise AssertionError("traversal did not terminate")
        return self._successors

    @successors.setter
    def successors(self, new_successors):
        self._successors = new_successors


class EqualByValueNode(Node):
    def __eq__(self, other):
        return isinstance(other, EqualByValueNode) and self.value == other.value

    def __hash__(self):
        return hash(self.value)


def build(edges, names, limit=20000):
    log = []
    nodes = {name: TrackingNode(name, log, limit) for name in names}
    for name, node in nodes.items():
        node.successors = [nodes[target] for target in edges.get(name, "")]
    return nodes, log


def expansion_order(log):
    """Collapse consecutive reads of the same node into one expansion."""
    order = []
    for value in log:
        if not order or order[-1] != value:
            order.append(value)
    return order


def test_start_is_goal():
    node = Node("a", successors=[])
    assert breadth_first_search(node, node) is True


def test_start_is_goal_does_not_expand():
    nodes, log = build({"a": "b"}, "ab")
    assert breadth_first_search(nodes["a"], nodes["a"]) is True
    assert log == []


def test_direct_successor_is_reachable():
    goal = Node("b", successors=[])
    start = Node("a", successors=[goal])
    assert breadth_first_search(start, goal) is True


def test_isolated_nodes_are_unreachable():
    start = Node("a", successors=[])
    goal = Node("b", successors=[])
    assert breadth_first_search(start, goal) is False


def test_edges_are_directed():
    goal = Node("b", successors=[])
    start = Node("a", successors=[])
    goal.successors = [start]
    assert breadth_first_search(goal, start) is True
    assert breadth_first_search(start, goal) is False


@pytest.mark.parametrize("goal", ["a", "b", "c", "d", "e", "f"])
def test_every_node_in_tree_is_reachable_from_root(goal):
    nodes, _ = build({"a": "bc", "b": "de", "c": "f"}, "abcdef")
    assert breadth_first_search(nodes["a"], nodes[goal]) is True


@pytest.mark.parametrize(
    "start, goal",
    [("b", "a"), ("b", "c"), ("b", "f"), ("c", "d"), ("f", "a"), ("d", "e")],
)
def test_unreachable_pairs_in_tree(start, goal):
    nodes, _ = build({"a": "bc", "b": "de", "c": "f"}, "abcdef")
    assert breadth_first_search(nodes[start], nodes[goal]) is False


def test_goal_reachable_only_through_last_successor():
    nodes, _ = build({"a": "bcd", "d": "e"}, "abcde")
    assert breadth_first_search(nodes["a"], nodes["e"]) is True


def test_goal_reachable_only_through_first_successor():
    nodes, _ = build({"a": "bcd", "b": "e"}, "abcde")
    assert breadth_first_search(nodes["a"], nodes["e"]) is True


def test_self_loop_unreachable_goal_terminates():
    nodes, log = build({"a": "a"}, "ab", limit=100)
    assert breadth_first_search(nodes["a"], nodes["b"]) is False
    assert expansion_order(log) == ["a"]
    assert len(log) <= 2


@pytest.mark.parametrize("goal", ["a", "b", "c"])
def test_cycle_reachable_nodes(goal):
    nodes, _ = build({"a": "b", "b": "c", "c": "a"}, "abc", limit=100)
    assert breadth_first_search(nodes["a"], nodes[goal]) is True


def test_cycle_unreachable_goal_terminates():
    nodes, log = build({"a": "b", "b": "c", "c": "a"}, "abcz", limit=100)
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == ["a", "b", "c"]


def test_goal_beyond_cycle_is_found():
    nodes, _ = build({"a": "b", "b": "ac", "c": "d"}, "abcd", limit=100)
    assert breadth_first_search(nodes["a"], nodes["d"]) is True


def test_shared_descendant_is_expanded_once():
    nodes, log = build({"a": "bc", "b": "d", "c": "d", "d": "e"}, "abcdez")
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == ["a", "b", "c", "d", "e"]


def test_complete_graph_expands_each_node_once():
    names = "abcde"
    edges = {name: names for name in names}
    nodes, log = build(edges, names + "z", limit=200)
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == list(names)


def test_duplicate_successors_still_terminate():
    nodes, _ = build({"a": "bb", "b": "aa"}, "abz", limit=100)
    assert breadth_first_search(nodes["a"], nodes["z"]) is False


def test_traversal_is_breadth_first():
    nodes, log = build(
        {"a": "bc", "b": "de", "c": "fg", "d": "h"}, "abcdefghz"
    )
    assert breadth_first_search(nodes["a"], nodes["z"]) is False
    assert expansion_order(log) == list("abcdefgh")


def test_search_stops_when_goal_is_dequeued():
    nodes, log = build({"a": "bcd", "b": "e", "c": "f", "d": "g"}, "abcdefg")
    assert breadth_first_search(nodes["a"], nodes["c"]) is True
    assert expansion_order(log) == ["a", "b"]


def test_shallow_goal_found_without_descending_deep_branch():
    nodes, log = build({"a": "bc", "b": "d", "d": "e"}, "abcde")
    assert breadth_first_search(nodes["a"], nodes["c"]) is True
    assert expansion_order(log) == ["a", "b"]


def test_equal_but_distinct_node_is_not_the_goal():
    start = EqualByValueNode(1, successors=[])
    goal = EqualByValueNode(1, successors=[])
    assert breadth_first_search(start, goal) is False


def test_nodes_with_same_value_are_distinct():
    start = Node("same", successors=[])
    goal = Node("same", successors=[])
    assert breadth_first_search(start, goal) is False


def test_long_chain_reachable():
    chain = [Node(i, successors=[]) for i in range(5000)]
    for current, following in zip(chain, chain[1:]):
        current.successors = [following]
    assert breadth_first_search(chain[0], chain[-1]) is True
    assert breadth_first_search(chain[-1], chain[0]) is False


def test_search_does_not_modify_graph():
    b = Node("b", successors=[])
    a = Node("a", successors=[b])
    b.successors = [a]
    goal = Node("z", successors=[])
    assert breadth_first_search(a, goal) is False
    assert a.successors == [b]
    assert b.successors == [a]


def test_repeated_calls_are_independent():
    nodes, _ = build({"a": "b", "b": "c"}, "abc")
    assert breadth_first_search(nodes["a"], nodes["c"]) is True
    assert breadth_first_search(nodes["a"], nodes["c"]) is True
    assert breadth_first_search(nodes["c"], nodes["a"]) is False


def test_start_without_successors_attribute_raises():
    with pytest.raises(AttributeError):
        breadth_first_search(object(), Node("z", successors=[]))

import pytest

from depth_first_search import depth_first_search
from node import Node


def make_graph(count, edges):
    nodes = [Node(i, successors=[]) for i in range(count)]
    for source, target in edges:
        nodes[source].successors.append(nodes[target])
    return nodes


class CountingNode:
    """Node that records expansions and fails fast on a repeated expansion."""

    def __init__(self, name, log):
        self.name = name
        self.log = log
        self.children = []

    @property
    def successors(self):
        assert self.name not in self.log, "node expanded more than once"
        self.log.append(self.name)
        return self.children


def make_counting_graph(count, edges):
    log = []
    nodes = [CountingNode(i, log) for i in range(count)]
    for source, target in edges:
        nodes[source].children.append(nodes[target])
    return nodes, log


def test_start_is_goal():
    node = Node("a", successors=[])
    assert depth_first_search(node, node) is True


def test_start_is_goal_with_self_loop():
    nodes = make_graph(1, [(0, 0)])
    assert depth_first_search(nodes[0], nodes[0]) is True


def test_direct_successor():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[0], nodes[1]) is True


def test_edges_are_directed():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[1], nodes[0]) is False


def test_disconnected_nodes():
    nodes = make_graph(2, [])
    assert depth_first_search(nodes[0], nodes[1]) is False


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        (0, 1, True),
        (0, 2, True),
        (0, 3, True),
        (0, 4, True),
        (1, 3, True),
        (1, 2, False),
        (2, 4, True),
        (3, 0, False),
        (4, 3, False),
        (0, 5, False),
        (5, 0, False),
        (5, 5, True),
    ],
)
def test_branching_graph(start, goal, expected):
    nodes = make_graph(6, [(0, 1), (0, 2), (1, 3), (2, 4)])
    assert depth_first_search(nodes[start], nodes[goal]) is expected


@pytest.mark.parametrize("goal", [1, 2, 3])
def test_goal_in_any_successor_position(goal):
    nodes = make_graph(4, [(0, 1), (0, 2), (0, 3)])
    assert depth_first_search(nodes[0], nodes[goal]) is True


def test_backtracks_after_dead_end():
    nodes = make_graph(5, [(0, 1), (1, 2), (0, 3), (3, 4)])
    assert depth_first_search(nodes[0], nodes[4]) is True


def test_self_loop_unreachable_goal():
    nodes = make_graph(2, [(0, 0)])
    assert depth_first_search(nodes[0], nodes[1]) is False


def test_self_loop_before_goal_edge():
    nodes = make_graph(2, [(0, 0), (0, 1)])
    assert depth_first_search(nodes[0], nodes[1]) is True


def test_cycle_unreachable_goal():
    nodes = make_graph(4, [(0, 1), (1, 2), (2, 0)])
    assert depth_first_search(nodes[0], nodes[3]) is False


def test_cycle_with_exit_to_goal():
    nodes = make_graph(4, [(0, 1), (1, 2), (2, 0), (2, 3)])
    assert depth_first_search(nodes[0], nodes[3]) is True


def test_goal_reached_around_cycle():
    nodes = make_graph(3, [(0, 1), (1, 2), (2, 0)])
    assert depth_first_search(nodes[1], nodes[0]) is True


@pytest.mark.parametrize("length", [2, 10, 200])
def test_long_chain(length):
    nodes = make_graph(length, [(i, i + 1) for i in range(length - 1)])
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[-1], nodes[0]) is False


def test_repeated_calls_do_not_share_visited_state():
    nodes = make_graph(3, [(0, 1), (1, 2)])
    assert depth_first_search(nodes[0], nodes[2]) is True
    assert depth_first_search(nodes[0], nodes[2]) is True
    assert depth_first_search(nodes[1], nodes[2]) is True


def test_graph_is_not_modified():
    nodes = make_graph(3, [(0, 1), (1, 2), (2, 0)])
    depth_first_search(nodes[0], nodes[2])
    assert nodes[0].successors == [nodes[1]]
    assert nodes[1].successors == [nodes[2]]
    assert nodes[2].successors == [nodes[0]]


def test_distinct_node_with_same_value_is_not_goal():
    start = Node("same", successors=[])
    goal = Node("same", successors=[])
    assert depth_first_search(start, goal) is False


def test_goal_is_matched_by_identity_not_equality():
    class AlwaysEqualNode(Node):
        def __eq__(self, other):
            return isinstance(other, AlwaysEqualNode)

        def __hash__(self):
            return 1

    start = AlwaysEqualNode(successors=[])
    goal = AlwaysEqualNode(successors=[])
    assert depth_first_search(start, goal) is False


def test_each_node_expanded_once_in_dense_graph():
    size = 8
    edges = [(i, j) for i in range(size) for j in range(size)]
    nodes, log = make_counting_graph(size + 1, edges)
    assert depth_first_search(nodes[0], nodes[size]) is False
    assert sorted(log) == list(range(size))


def test_shared_descendant_expanded_once():
    nodes, log = make_counting_graph(5, [(0, 1), (0, 2), (1, 3), (2, 3)])
    assert depth_first_search(nodes[0], nodes[4]) is False
    assert log == [0, 1, 3, 2]


def test_search_is_depth_first_and_stops_at_goal():
    nodes, log = make_counting_graph(
        5, [(0, 1), (0, 2), (1, 3), (3, 4), (2, 4)]
    )
    assert depth_first_search(nodes[0], nodes[4]) is True
    assert log == [0, 1, 3]


def test_goal_is_not_expanded_when_it_is_start():
    nodes, log = make_counting_graph(2, [(0, 1)])
    assert depth_first_search(nodes[0], nodes[0]) is True
    assert log == []


def test_none_goal_is_unreachable():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[0], None) is False


def test_none_start_raises():
    goal = Node(successors=[])
    with pytest.raises(AttributeError):
        depth_first_search(None, goal)


def test_start_without_successors_attribute_raises():
    with pytest.raises(AttributeError):
        depth_first_search(object(), object())

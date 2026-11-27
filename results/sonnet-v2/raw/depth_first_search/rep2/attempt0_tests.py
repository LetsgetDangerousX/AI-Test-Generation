import pytest

from depth_first_search import depth_first_search
from node import Node


def make_node(value=None):
    # Always pass a fresh list: Node's default list is shared between instances.
    return Node(value, successors=[])


def make_graph(size, edges):
    nodes = [make_node(i) for i in range(size)]
    for source, target in edges:
        nodes[source].successors.append(nodes[target])
    return nodes


class TrackingNode:
    def __init__(self, name, log):
        self.name = name
        self.log = log
        self.children = []

    @property
    def successors(self):
        self.log.append(self.name)
        return self.children


def test_start_is_goal_isolated_node():
    node = make_node("a")
    assert depth_first_search(node, node) is True


def test_start_is_goal_with_successors():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[0], nodes[0]) is True


def test_isolated_start_cannot_reach_other_node():
    assert depth_first_search(make_node("a"), make_node("b")) is False


def test_direct_successor_is_reachable():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[0], nodes[1]) is True


def test_edges_are_directed():
    nodes = make_graph(2, [(0, 1)])
    assert depth_first_search(nodes[1], nodes[0]) is False


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        (0, 1, True),
        (0, 4, True),
        (2, 4, True),
        (3, 4, True),
        (4, 4, True),
        (4, 0, False),
        (3, 2, False),
        (1, 0, False),
    ],
)
def test_chain(start, goal, expected):
    nodes = make_graph(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    assert depth_first_search(nodes[start], nodes[goal]) is expected


@pytest.mark.parametrize("goal", [1, 2, 3, 4, 5, 6])
def test_every_branch_of_tree_is_searched(goal):
    nodes = make_graph(7, [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)])
    assert depth_first_search(nodes[0], nodes[goal]) is True


@pytest.mark.parametrize("start, goal", [(1, 2), (3, 4), (1, 5), (2, 0)])
def test_tree_sibling_and_parent_unreachable(start, goal):
    nodes = make_graph(7, [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)])
    assert depth_first_search(nodes[start], nodes[goal]) is False


def test_goal_found_after_several_dead_ends():
    nodes = make_graph(6, [(0, 1), (0, 2), (0, 3), (1, 4), (3, 5)])
    assert depth_first_search(nodes[0], nodes[5]) is True


def test_self_loop_unreachable_goal():
    nodes = make_graph(2, [(0, 0)])
    assert depth_first_search(nodes[0], nodes[1]) is False


def test_self_loop_before_edge_to_goal():
    nodes = make_graph(2, [(0, 0), (0, 1)])
    assert depth_first_search(nodes[0], nodes[1]) is True


def test_cycle_unreachable_goal_terminates():
    nodes = make_graph(4, [(0, 1), (1, 2), (2, 0)])
    assert depth_first_search(nodes[0], nodes[3]) is False


def test_cycle_with_exit_to_goal():
    nodes = make_graph(4, [(0, 1), (1, 2), (2, 0), (2, 3)])
    assert depth_first_search(nodes[0], nodes[3]) is True


@pytest.mark.parametrize("start", [0, 1, 2])
@pytest.mark.parametrize("goal", [0, 1, 2])
def test_all_pairs_in_cycle_are_reachable(start, goal):
    nodes = make_graph(3, [(0, 1), (1, 2), (2, 0)])
    assert depth_first_search(nodes[start], nodes[goal]) is True


def test_disconnected_components():
    nodes = make_graph(4, [(0, 1), (2, 3)])
    assert depth_first_search(nodes[0], nodes[3]) is False


def test_repeated_calls_do_not_share_visited_state():
    nodes = make_graph(3, [(0, 1), (1, 2)])
    assert depth_first_search(nodes[0], nodes[2]) is True
    assert depth_first_search(nodes[0], nodes[2]) is True
    assert depth_first_search(nodes[1], nodes[2]) is True


def test_result_reflects_graph_changes_between_calls():
    start, goal = make_node("start"), make_node("goal")
    assert depth_first_search(start, goal) is False
    start.successors.append(goal)
    assert depth_first_search(start, goal) is True


def test_nodes_with_same_value_are_distinct():
    start = make_node("same")
    other = make_node("same")
    goal = make_node("same")
    start.successors.append(other)
    assert depth_first_search(start, goal) is False


def test_graph_is_not_modified():
    nodes = make_graph(3, [(0, 1), (1, 2), (2, 0)])
    depth_first_search(nodes[0], make_node("missing"))
    assert nodes[0].successors == [nodes[1]]
    assert nodes[1].successors == [nodes[2]]
    assert nodes[2].successors == [nodes[0]]


@pytest.mark.parametrize("container", [list, tuple, iter])
def test_successors_may_be_any_iterable(container):
    goal = make_node("goal")
    dead_end = make_node("dead")
    start = Node("start", successors=container([dead_end, goal]))
    assert depth_first_search(start, goal) is True


def test_moderately_deep_chain():
    size = 200
    nodes = make_graph(size, [(i, i + 1) for i in range(size - 1)])
    assert depth_first_search(nodes[0], nodes[-1]) is True


def test_traversal_is_depth_first_and_expands_each_node_once():
    log = []
    a, b, c, d, e = (TrackingNode(name, log) for name in "abcde")
    a.children = [b, c]
    b.children = [d]
    c.children = [d, a]
    d.children = [e, b]
    goal = TrackingNode("goal", log)

    assert depth_first_search(a, goal) is False
    assert log == ["a", "b", "d", "e", "c"]


def test_densely_connected_graph_expands_each_node_once():
    log = []
    nodes = [TrackingNode(i, log) for i in range(8)]
    for node in nodes:
        node.children = list(nodes)

    assert depth_first_search(nodes[0], TrackingNode("goal", log)) is False
    assert sorted(log) == list(range(8))


def test_goal_node_is_not_expanded():
    log = []
    start = TrackingNode("start", log)
    goal = TrackingNode("goal", log)
    start.children = [goal]

    assert depth_first_search(start, goal) is True
    assert log == ["start"]


def test_start_without_successors_attribute_raises():
    with pytest.raises(AttributeError):
        depth_first_search(object(), make_node("goal"))


def test_non_iterable_successors_raises():
    start = Node("start", successors=None)
    with pytest.raises(TypeError):
        depth_first_search(start, make_node("goal"))

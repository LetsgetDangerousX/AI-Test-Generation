import pytest

from depth_first_search import depth_first_search
from node import Node


def make_graph(adjacency):
    """Build a dict of name -> Node from a dict of name -> successor names."""
    nodes = {name: Node(name, successors=[]) for name in adjacency}
    for name, successor_names in adjacency.items():
        nodes[name].successors = [nodes[s] for s in successor_names]
    return nodes


class CountingNode:
    """Node that records how many times its successors are read."""

    def __init__(self, name):
        self.name = name
        self.reads = 0
        self._successors = []

    @property
    def successors(self):
        self.reads += 1
        return self._successors


class EqualByValueNode(Node):
    def __eq__(self, other):
        return isinstance(other, EqualByValueNode) and self.value == other.value

    def __hash__(self):
        return hash(self.value)


def test_start_is_goal():
    node = Node("a", successors=[])
    assert depth_first_search(node, node) is True


def test_start_is_goal_with_successors():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["a"], g["a"]) is True


def test_distinct_isolated_nodes():
    a = Node("a", successors=[])
    b = Node("b", successors=[])
    assert depth_first_search(a, b) is False


def test_direct_successor():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["a"], g["b"]) is True


def test_edges_are_directed():
    g = make_graph({"a": ["b"], "b": []})
    assert depth_first_search(g["b"], g["a"]) is False


@pytest.mark.parametrize(
    "start, goal, expected",
    [
        ("a", "b", True),
        ("a", "c", True),
        ("a", "d", True),
        ("b", "d", True),
        ("c", "d", True),
        ("d", "a", False),
        ("c", "b", False),
        ("b", "a", False),
    ],
)
def test_chain(start, goal, expected):
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["d"], "d": []})
    assert depth_first_search(g[start], g[goal]) is expected


@pytest.mark.parametrize("goal", ["b", "c", "d", "e", "f", "g"])
def test_every_branch_of_tree_is_searched(goal):
    g = make_graph(
        {
            "a": ["b", "c"],
            "b": ["d", "e"],
            "c": ["f", "g"],
            "d": [],
            "e": [],
            "f": [],
            "g": [],
        }
    )
    assert depth_first_search(g["a"], g[goal]) is True


@pytest.mark.parametrize("start, goal", [("b", "c"), ("c", "e"), ("d", "e")])
def test_tree_siblings_unreachable(start, goal):
    g = make_graph(
        {"a": ["b", "c"], "b": ["d"], "c": [], "d": [], "e": []}
    )
    assert depth_first_search(g[start], g[goal]) is False


def test_goal_found_after_dead_end_branches():
    g = make_graph(
        {"a": ["b", "c", "d"], "b": [], "c": [], "d": ["e"], "e": []}
    )
    assert depth_first_search(g["a"], g["e"]) is True


def test_self_loop_unreachable_goal():
    g = make_graph({"a": ["a"], "b": []})
    assert depth_first_search(g["a"], g["b"]) is False


def test_self_loop_before_goal_edge():
    g = make_graph({"a": ["a", "b"], "b": []})
    assert depth_first_search(g["a"], g["b"]) is True


def test_cycle_unreachable_goal():
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["a"], "d": []})
    assert depth_first_search(g["a"], g["d"]) is False


def test_cycle_with_exit_to_goal():
    g = make_graph({"a": ["b"], "b": ["a", "c"], "c": []})
    assert depth_first_search(g["a"], g["c"]) is True


@pytest.mark.parametrize("start", ["a", "b", "c"])
@pytest.mark.parametrize("goal", ["a", "b", "c"])
def test_all_pairs_in_cycle_reachable(start, goal):
    g = make_graph({"a": ["b"], "b": ["c"], "c": ["a"]})
    assert depth_first_search(g[start], g[goal]) is True


def test_diamond():
    g = make_graph({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []})
    assert depth_first_search(g["a"], g["d"]) is True


def test_disconnected_component_unreachable():
    g = make_graph({"a": ["b"], "b": [], "c": ["d"], "d": []})
    assert depth_first_search(g["a"], g["d"]) is False


def test_incoming_edge_to_start_does_not_make_goal_reachable():
    g = make_graph({"a": [], "b": ["a"]})
    assert depth_first_search(g["a"], g["b"]) is False


def test_repeated_calls_do_not_share_visited_state():
    g = make_graph({"a": ["b"], "b": ["c"], "c": []})
    assert depth_first_search(g["a"], g["c"]) is True
    assert depth_first_search(g["a"], g["c"]) is True


def test_failed_search_does_not_affect_later_search():
    g = make_graph({"a": ["b"], "b": [], "c": []})
    assert depth_first_search(g["a"], g["c"]) is False
    assert depth_first_search(g["a"], g["b"]) is True


def test_graph_is_not_modified():
    g = make_graph({"a": ["b", "c"], "b": ["a"], "c": []})
    before = {name: list(node.successors) for name, node in g.items()}
    depth_first_search(g["a"], g["c"])
    assert {name: node.successors for name, node in g.items()} == before


def test_goal_is_matched_by_identity_not_equality():
    twin = EqualByValueNode("goal", successors=[])
    start = EqualByValueNode("start", successors=[twin])
    goal = EqualByValueNode("goal", successors=[])
    assert depth_first_search(start, goal) is False


def test_duplicate_values_are_distinct_nodes():
    goal = Node("same", successors=[])
    middle = Node("same", successors=[goal])
    start = Node("same", successors=[middle])
    assert depth_first_search(start, goal) is True


def test_successors_may_be_a_tuple():
    goal = Node("b", successors=())
    start = Node("a", successors=(goal,))
    assert depth_first_search(start, goal) is True


def test_moderately_deep_chain():
    nodes = [Node(i, successors=[]) for i in range(200)]
    for current, following in zip(nodes, nodes[1:]):
        current.successors = [following]
    assert depth_first_search(nodes[0], nodes[-1]) is True
    assert depth_first_search(nodes[-1], nodes[0]) is False


def test_each_reachable_node_expanded_exactly_once():
    nodes = [CountingNode(i) for i in range(12)]
    for i, node in enumerate(nodes):
        node._successors = nodes[i + 1:i + 3]
    goal = CountingNode("goal")
    assert depth_first_search(nodes[0], goal) is False
    assert [node.reads for node in nodes] == [1] * 12
    assert goal.reads == 0


def test_search_stops_once_goal_found():
    start, goal, later = (CountingNode(n) for n in ("start", "goal", "later"))
    start._successors = [goal, later]
    assert depth_first_search(start, goal) is True
    assert goal.reads == 0
    assert later.reads == 0


def test_search_is_depth_first():
    start, deep, goal, sibling = (
        CountingNode(n) for n in ("start", "deep", "goal", "sibling")
    )
    start._successors = [deep, sibling]
    deep._successors = [goal]
    assert depth_first_search(start, goal) is True
    assert sibling.reads == 0


def test_none_start_with_node_goal_raises():
    with pytest.raises(AttributeError):
        depth_first_search(None, Node("a", successors=[]))


def test_start_without_successors_attribute_raises():
    with pytest.raises(AttributeError):
        depth_first_search(object(), object())


def test_non_iterable_successors_raises():
    start = Node("a", successors=None)
    goal = Node("b", successors=[])
    with pytest.raises(TypeError):
        depth_first_search(start, goal)


def test_unhashable_start_raises():
    with pytest.raises(TypeError):
        depth_first_search([], Node("a", successors=[]))

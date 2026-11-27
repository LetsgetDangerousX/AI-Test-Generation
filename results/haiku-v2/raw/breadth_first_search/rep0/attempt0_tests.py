import pytest

from node import Node
from breadth_first_search import breadth_first_search


def build_graph(edges, extra_nodes=()):
    """Build a digraph of Node objects from (src, dst) name pairs.

    Every Node gets its own fresh successors list, because the default
    list in node.Node.__init__ is shared across all instances.
    """
    names = {}
    for a, b in edges:
        names[a] = None
        names[b] = None
    for x in extra_nodes:
        names[x] = None
    nodes = {name: Node(name, successors=[]) for name in names}
    for a, b in edges:
        nodes[a].successors.append(nodes[b])
    return nodes


class Impostor:
    """Compares equal to everything but is not any graph node."""

    def __eq__(self, other):
        return True

    def __hash__(self):
        return 0


# (start, goal, edges, expected)
REACHABILITY_CASES = [
    ("a", "a", [], True),
    ("a", "b", [("a", "b")], True),
    ("b", "a", [("a", "b")], False),
    ("a", "c", [("a", "b"), ("b", "c")], True),
    ("a", "c", [("a", "b"), ("c", "b")], False),
    ("a", "d", [("a", "b"), ("b", "c"), ("c", "a")], False),
    ("a", "c", [("a", "b"), ("b", "c"), ("c", "a")], True),
    ("a", "a", [("a", "a")], True),
    ("a", "z", [("a", "a")], False),
    ("a", "d", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")], True),
    ("a", "x", [("a", "p"), ("a", "q"), ("p", "x"), ("q", "x")], True),
    ("a", "x", [("a", "b"), ("c", "x")], False),
    ("a", "e", [("a", "b"), ("b", "c"), ("c", "d")], False),
    ("a", "d", [("a", "b"), ("b", "a"), ("b", "c"), ("c", "d")], True),
]


@pytest.mark.parametrize("start, goal, edges, expected", REACHABILITY_CASES)
def test_reachability_table(start, goal, edges, expected):
    nodes = build_graph(edges, extra_nodes=[start, goal])
    assert breadth_first_search(nodes[start], nodes[goal]) is expected


def test_start_equals_goal_returns_true_immediately():
    n = Node("solo", successors=[])
    assert breadth_first_search(n, n) is True


def test_isolated_start_not_goal_returns_false():
    start = Node("s", successors=[])
    goal = Node("g", successors=[])
    assert breadth_first_search(start, goal) is False


def test_start_with_successors_but_goal_is_start_returns_true():
    nodes = build_graph([("a", "b"), ("a", "c")])
    assert breadth_first_search(nodes["a"], nodes["a"]) is True


def test_return_type_is_exact_bool_true():
    nodes = build_graph([("a", "b")])
    result = breadth_first_search(nodes["a"], nodes["b"])
    assert type(result) is bool
    assert result is True


def test_return_type_is_exact_bool_false():
    nodes = build_graph([("a", "b")])
    result = breadth_first_search(nodes["b"], nodes["a"])
    assert type(result) is bool
    assert result is False


@pytest.mark.parametrize("length", [1, 2, 5, 50, 500, 2000])
def test_long_forward_chain_reaches_end(length):
    names = [f"n{i}" for i in range(length + 1)]
    edges = list(zip(names, names[1:]))
    nodes = build_graph(edges, extra_nodes=names)
    assert breadth_first_search(nodes[names[0]], nodes[names[-1]]) is True


@pytest.mark.parametrize("length", [1, 2, 5, 50, 500])
def test_long_chain_reverse_direction_is_false(length):
    names = [f"n{i}" for i in range(length + 1)]
    edges = list(zip(names, names[1:]))
    nodes = build_graph(edges, extra_nodes=names)
    assert breadth_first_search(nodes[names[-1]], nodes[names[0]]) is False


def test_chain_broken_in_middle_is_unreachable():
    names = [f"n{i}" for i in range(20)]
    edges = [(names[i], names[i + 1]) for i in range(19) if i != 10]
    nodes = build_graph(edges, extra_nodes=names)
    assert breadth_first_search(nodes["n0"], nodes["n19"]) is False
    assert breadth_first_search(nodes["n0"], nodes["n10"]) is True
    assert breadth_first_search(nodes["n0"], nodes["n11"]) is False


@pytest.mark.parametrize("width", [1, 2, 10, 200])
def test_wide_fanout_goal_is_last_successor(width):
    targets = [f"t{i}" for i in range(width)]
    edges = [("s", t) for t in targets]
    nodes = build_graph(edges, extra_nodes=["s"])
    assert breadth_first_search(nodes["s"], nodes[targets[-1]]) is True


def test_wide_fanout_goal_not_present_is_false():
    targets = [f"t{i}" for i in range(200)]
    edges = [("s", t) for t in targets]
    nodes = build_graph(edges, extra_nodes=["s", "missing"])
    assert breadth_first_search(nodes["s"], nodes["missing"]) is False


def test_goal_reachable_only_through_shared_successor():
    # Both s->a and s->b lead to x; x must be reached via the seen-set path.
    nodes = build_graph([("s", "a"), ("s", "b"), ("a", "x"), ("b", "x")])
    assert breadth_first_search(nodes["s"], nodes["x"]) is True


def test_goal_reachable_only_through_second_branch_deep():
    # Left branch is a dead end; only the right branch reaches goal.
    edges = [
        ("s", "l1"), ("l1", "l2"), ("l2", "l3"),
        ("s", "r1"), ("r1", "r2"), ("r2", "goal"),
    ]
    nodes = build_graph(edges)
    assert breadth_first_search(nodes["s"], nodes["goal"]) is True


def test_dense_complete_graph_finds_every_node():
    names = [f"v{i}" for i in range(30)]
    edges = [(a, b) for a in names for b in names if a != b]
    nodes = build_graph(edges, extra_nodes=names)
    for name in names:
        assert breadth_first_search(nodes["v0"], nodes[name]) is True


def test_cycle_terminates_with_false_when_goal_unreachable():
    nodes = build_graph([("a", "b"), ("b", "c"), ("c", "a"), ("c", "c")],
                        extra_nodes=["out"])
    assert breadth_first_search(nodes["a"], nodes["out"]) is False


def test_large_cycle_terminates():
    names = [f"c{i}" for i in range(300)]
    edges = [(names[i], names[(i + 1) % 300]) for i in range(300)]
    nodes = build_graph(edges, extra_nodes=["unreachable"])
    assert breadth_first_search(nodes["c0"], nodes["c299"]) is True
    assert breadth_first_search(nodes["c0"], nodes["unreachable"]) is False


def test_edge_direction_matters_for_diamond():
    edges = [("s", "l"), ("s", "r"), ("l", "t"), ("r", "t")]
    nodes = build_graph(edges)
    assert breadth_first_search(nodes["s"], nodes["t"]) is True
    assert breadth_first_search(nodes["t"], nodes["s"]) is False
    assert breadth_first_search(nodes["t"], nodes["l"]) is False


def test_disconnected_components_are_independent():
    nodes = build_graph([("a", "b"), ("c", "d")])
    assert breadth_first_search(nodes["a"], nodes["b"]) is True
    assert breadth_first_search(nodes["a"], nodes["d"]) is False
    assert breadth_first_search(nodes["c"], nodes["d"]) is True
    assert breadth_first_search(nodes["c"], nodes["b"]) is False


def test_dead_end_node_does_not_stop_search_of_other_branch():
    nodes = build_graph([("s", "dead"), ("s", "live"), ("live", "goal")])
    assert breadth_first_search(nodes["s"], nodes["goal"]) is True


def test_self_loop_does_not_affect_result():
    nodes = build_graph([("a", "a"), ("a", "b")])
    assert breadth_first_search(nodes["a"], nodes["b"]) is True
    assert breadth_first_search(nodes["a"], nodes["a"]) is True


def test_goal_matched_by_identity_not_equality():
    nodes = build_graph([("a", "b")])
    assert breadth_first_search(nodes["a"], Impostor()) is False


def test_separate_but_equal_looking_node_is_not_goal():
    nodes = build_graph([("a", "b")])
    lookalike = Node("b", successors=[])
    assert breadth_first_search(nodes["a"], lookalike) is False


def test_search_does_not_mutate_graph():
    nodes = build_graph([("a", "b"), ("b", "c"), ("c", "a"), ("a", "d")])
    snapshot = {name: list(n.successors) for name, n in nodes.items()}
    breadth_first_search(nodes["a"], nodes["c"])
    breadth_first_search(nodes["a"], nodes["missing_goal"] if "missing_goal" in nodes else Node("z", successors=[]))
    after = {name: list(n.successors) for name, n in nodes.items()}
    assert after == snapshot


def test_repeated_calls_give_same_result():
    nodes = build_graph([("a", "b"), ("b", "c")])
    results = [breadth_first_search(nodes["a"], nodes["c"]) for _ in range(5)]
    assert results == [True] * 5
    results = [breadth_first_search(nodes["c"], nodes["a"]) for _ in range(5)]
    assert results == [False] * 5


def test_goal_none_not_in_graph_is_false():
    nodes = build_graph([("a", "b")])
    assert breadth_first_search(nodes["a"], None) is False


def test_none_start_and_none_goal_returns_true():
    assert breadth_first_search(None, None) is True


def test_plain_object_start_equal_to_goal_returns_true():
    marker = object()
    assert breadth_first_search(marker, marker) is True


def test_non_node_start_without_successors_raises_attribute_error():
    goal = Node("g", successors=[])
    with pytest.raises(AttributeError):
        breadth_first_search(object(), goal)

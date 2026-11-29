import pytest

from shortest_path_length import shortest_path_length, get, insert_or_update

INF = float("inf")


class GNode:
    """Minimal graph node. Identity-based equality/hash; ordered by name so
    (distance, node) tuples can be compared when distances tie."""

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __lt__(self, other):
        return self.name < other.name

    def __repr__(self):
        return f"GNode({self.name!r})"


def build(names, edges):
    """Build a directed graph.

    names: iterable of node names (creates isolated nodes too)
    edges: iterable of (src_name, dst_name, length)
    Returns (nodes_by_name, length_by_edge).
    """
    nodes = {name: GNode(name) for name in names}
    length_by_edge = {}
    for src, dst, length in edges:
        s, d = nodes[src], nodes[dst]
        s.successors.append(d)
        length_by_edge[(s, d)] = length
    return nodes, length_by_edge


# ---------------------------------------------------------------------------
# shortest_path_length: basic and boundary cases
# ---------------------------------------------------------------------------

def test_start_is_goal_returns_zero():
    nodes, lbe = build(["S", "A"], [("S", "A", 4)])
    assert shortest_path_length(lbe, nodes["S"], nodes["S"]) == 0


def test_start_is_goal_with_empty_length_dict_returns_zero():
    # Goal check happens before edges are examined, so no lookup is needed.
    nodes, lbe = build(["S"], [])
    assert shortest_path_length(lbe, nodes["S"], nodes["S"]) == 0


def test_single_direct_edge():
    nodes, lbe = build(["S", "G"], [("S", "G", 7)])
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 7


def test_single_edge_of_length_one():
    nodes, lbe = build(["S", "G"], [("S", "G", 1)])
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 1


@pytest.mark.parametrize(
    "lengths, expected",
    [
        ((1,), 1),
        ((1, 2, 3), 6),
        ((5, 5, 5, 5), 20),
        ((1000000, 1), 1000001),
    ],
)
def test_chain_sums_edge_lengths(lengths, expected):
    names = [f"n{i}" for i in range(len(lengths) + 1)]
    edges = [(names[i], names[i + 1], length) for i, length in enumerate(lengths)]
    nodes, lbe = build(names, edges)
    assert shortest_path_length(lbe, nodes[names[0]], nodes[names[-1]]) == expected


def test_long_chain_of_unit_edges():
    names = [f"n{i}" for i in range(300)]
    edges = [(names[i], names[i + 1], 1) for i in range(len(names) - 1)]
    nodes, lbe = build(names, edges)
    assert shortest_path_length(lbe, nodes[names[0]], nodes[names[-1]]) == 299


def test_float_lengths_are_summed_exactly():
    nodes, lbe = build(["S", "A", "G"], [("S", "A", 0.5), ("A", "G", 0.25)])
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 0.75


# ---------------------------------------------------------------------------
# shortest_path_length: choosing among multiple routes
# ---------------------------------------------------------------------------

def test_diamond_prefers_shorter_route_discovered_later():
    # Route via A costs 1+5=6, route via B costs 4+1=5.
    # Node G is first reached via A (6), then improved via B (5).
    nodes, lbe = build(
        ["S", "A", "B", "G"],
        [("S", "A", 1), ("S", "B", 4), ("A", "G", 5), ("B", "G", 1)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 5


def test_longer_chain_beats_long_direct_edge():
    nodes, lbe = build(
        ["S", "A", "B", "G"],
        [("S", "G", 10), ("S", "A", 1), ("A", "B", 1), ("B", "G", 1)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 3


def test_shorter_path_to_intermediate_node_improves_goal_distance():
    # Shortest to A is 1+1=2 (via B), so G is 2+1=3.
    # Direct S->A costs 3, which would give G=4.
    nodes, lbe = build(
        ["S", "A", "B", "G"],
        [("S", "A", 3), ("S", "B", 1), ("B", "A", 1), ("A", "G", 1)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 3


def test_direct_edge_loses_to_two_hop_path_when_cheaper():
    nodes, lbe = build(
        ["S", "M", "G"],
        [("S", "G", 5), ("S", "M", 2), ("M", "G", 2)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 4


def test_direct_edge_wins_over_two_hop_path_when_cheaper():
    nodes, lbe = build(
        ["S", "M", "G"],
        [("S", "G", 3), ("S", "M", 2), ("M", "G", 2)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 3


@pytest.mark.parametrize("goal_index", range(5))
def test_star_graph_returns_length_of_each_spoke(goal_index):
    lengths = [5, 2, 9, 1, 7]
    spokes = [f"N{i}" for i in range(len(lengths))]
    edges = [("S", spoke, length) for spoke, length in zip(spokes, lengths)]
    nodes, lbe = build(["S"] + spokes, edges)
    goal = nodes[spokes[goal_index]]
    assert shortest_path_length(lbe, nodes["S"], goal) == lengths[goal_index]


# ---------------------------------------------------------------------------
# shortest_path_length: cycles and unreachable goals
# ---------------------------------------------------------------------------

def test_cycle_back_to_start_does_not_loop_forever():
    nodes, lbe = build(
        ["S", "A", "G"],
        [("S", "A", 1), ("A", "S", 1), ("A", "G", 2)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 3


def test_cycle_among_intermediate_nodes_terminates():
    nodes, lbe = build(
        ["S", "A", "B", "G"],
        [("S", "A", 1), ("A", "B", 1), ("B", "A", 1), ("B", "G", 4)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 6


@pytest.mark.parametrize(
    "names, edges",
    [
        (["S", "G"], []),                                  # no edges at all
        (["S", "A", "G"], [("S", "A", 1)]),                # dead end
        (["S", "A", "G"], [("A", "S", 1)]),                # only incoming to start
        (["S", "A", "B", "G"], [("S", "A", 1), ("B", "G", 1)]),  # disconnected
    ],
)
def test_unreachable_goal_returns_infinity(names, edges):
    nodes, lbe = build(names, edges)
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == INF


# ---------------------------------------------------------------------------
# shortest_path_length: input handling and error conditions
# ---------------------------------------------------------------------------

def test_edges_not_on_any_path_are_ignored():
    nodes, lbe = build(
        ["S", "G", "X", "Y"],
        [("S", "G", 5), ("X", "Y", 1)],
    )
    assert shortest_path_length(lbe, nodes["S"], nodes["G"]) == 5


def test_length_dict_is_not_mutated():
    nodes, lbe = build(
        ["S", "A", "G"],
        [("S", "A", 2), ("A", "G", 3), ("S", "G", 9)],
    )
    before = dict(lbe)
    shortest_path_length(lbe, nodes["S"], nodes["G"])
    assert lbe == before


def test_repeated_calls_are_independent():
    nodes, lbe = build(["S", "A", "G"], [("S", "A", 2), ("A", "G", 3)])
    first = shortest_path_length(lbe, nodes["S"], nodes["G"])
    second = shortest_path_length(lbe, nodes["S"], nodes["G"])
    assert first == second == 5


def test_missing_edge_length_raises_key_error():
    nodes, lbe = build(["S", "A"], [("S", "A", 1)])
    del lbe[(nodes["S"], nodes["A"])]
    with pytest.raises(KeyError):
        shortest_path_length(lbe, nodes["S"], nodes["A"])


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

def test_get_returns_distance_of_present_node():
    a, b = GNode("a"), GNode("b")
    heap = [(3, a), (5, b)]
    assert get(heap, a) == 3
    assert get(heap, b) == 5


def test_get_returns_zero_for_absent_node():
    a, b = GNode("a"), GNode("b")
    assert get([(3, a)], b) == 0


def test_get_on_empty_heap_returns_zero():
    assert get([], GNode("a")) == 0


def test_get_does_not_modify_heap():
    a, b = GNode("a"), GNode("b")
    heap = [(3, a), (5, b)]
    snapshot = list(heap)
    get(heap, b)
    assert heap == snapshot


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_adds_entry():
    a = GNode("a")
    heap = []
    insert_or_update(heap, (4, a))
    assert heap == [(4, a)]


def test_insert_new_node_increases_size():
    a, b = GNode("a"), GNode("b")
    heap = [(4, a)]
    insert_or_update(heap, (7, b))
    assert len(heap) == 2
    assert get(heap, a) == 4
    assert get(heap, b) == 7


def test_insert_existing_node_updates_distance_without_duplicating():
    a, b = GNode("a"), GNode("b")
    heap = [(4, a), (7, b)]
    insert_or_update(heap, (2, a))
    assert len(heap) == 2
    assert get(heap, a) == 2
    assert get(heap, b) == 7
    assert sum(1 for _, n in heap if n is a) == 1


def test_insert_existing_node_leaves_other_entries_untouched():
    a, b, c = GNode("a"), GNode("b"), GNode("c")
    heap = [(4, a), (7, b), (9, c)]
    insert_or_update(heap, (1, b))
    assert get(heap, a) == 4
    assert get(heap, c) == 9
    assert get(heap, b) == 1


def test_insert_or_update_returns_none():
    a = GNode("a")
    heap = []
    assert insert_or_update(heap, (4, a)) is None
    assert insert_or_update(heap, (2, a)) is None


def test_heap_root_is_minimum_after_new_inserts():
    nodes = [GNode(n) for n in "abcd"]
    heap = []
    for node, dist in zip(nodes, [5, 1, 3, 8]):
        insert_or_update(heap, (dist, node))
    assert heap[0] == (1, nodes[1])


def test_inserting_same_node_twice_keeps_single_entry():
    a = GNode("a")
    heap = []
    insert_or_update(heap, (6, a))
    insert_or_update(heap, (3, a))
    assert len(heap) == 1
    assert get(heap, a) == 3

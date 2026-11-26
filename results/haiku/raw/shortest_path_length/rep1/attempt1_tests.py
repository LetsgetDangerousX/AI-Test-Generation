import math

import pytest

from shortest_path_length import shortest_path_length, get, insert_or_update


class _Node:
    """Minimal graph node with identity-based equality and a total order by name.

    The ordering lets heapq break distance ties without raising TypeError.
    """

    def __init__(self, name):
        self.name = name
        self.successors = []

    def __lt__(self, other):
        return self.name < other.name

    def __repr__(self):
        return f"_Node({self.name!r})"


def _build(edges, extra=()):
    """Build nodes and length_by_edge from (src, dst, length) triples.

    Successor order follows edge insertion order. Names in `extra` are
    created as nodes even if they have no edges.
    """
    nodes = {}

    def node(name):
        if name not in nodes:
            nodes[name] = _Node(name)
        return nodes[name]

    length_by_edge = {}
    for src, dst, length in edges:
        s, d = node(src), node(dst)
        s.successors.append(d)
        length_by_edge[(s, d)] = length
    for name in extra:
        node(name)
    return nodes, length_by_edge


def _chain(n, length):
    names = [f"n{i}" for i in range(n + 1)]
    edges = [(names[i], names[i + 1], length) for i in range(n)]
    nodes, length_by_edge = _build(edges, extra=names)
    return nodes, length_by_edge, nodes[names[0]], nodes[names[-1]]


def _floyd_warshall(names, edges):
    """Reference all-pairs shortest path matrix, indexed by position in names."""
    index = {name: i for i, name in enumerate(names)}
    k = len(names)
    dist = [[math.inf] * k for _ in range(k)]
    for i in range(k):
        dist[i][i] = 0
    for src, dst, length in edges:
        i, j = index[src], index[dst]
        dist[i][j] = min(dist[i][j], length)
    for m in range(k):
        for i in range(k):
            for j in range(k):
                if dist[i][m] + dist[m][j] < dist[i][j]:
                    dist[i][j] = dist[i][m] + dist[m][j]
    return dist


# ---------------------------------------------------------------------------
# shortest_path_length: basic and boundary cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_with_no_edges_returns_zero():
    nodes, length_by_edge = _build([], extra=["S"])
    s = nodes["S"]
    result = shortest_path_length(length_by_edge, s, s)
    assert result == 0
    assert result != math.inf


def test_start_equals_goal_with_outgoing_edges_returns_zero():
    nodes, length_by_edge = _build([("S", "A", 5)])
    s = nodes["S"]
    assert shortest_path_length(length_by_edge, s, s) == 0


def test_direct_edge_returns_its_length():
    nodes, length_by_edge = _build([("S", "G", 7)])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 7


@pytest.mark.parametrize("n_edges", [0, 1, 2, 5, 20])
@pytest.mark.parametrize("length", [1, 3, 0.5, 2.25])
def test_chain_sums_edge_lengths(n_edges, length):
    _, length_by_edge, start, goal = _chain(n_edges, length)
    assert shortest_path_length(length_by_edge, start, goal) == n_edges * length


def test_float_lengths_sum_exactly():
    nodes, length_by_edge = _build([("S", "A", 0.5), ("A", "G", 0.25)])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 0.75


def test_float_diamond_selects_smaller_total():
    nodes, length_by_edge = _build([
        ("S", "A", 0.5),
        ("S", "G", 1.0),
        ("A", "G", 0.25),
    ])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 0.75


def test_large_length_is_returned_exactly():
    nodes, length_by_edge = _build([("S", "G", 10 ** 12)])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 10 ** 12


# ---------------------------------------------------------------------------
# shortest_path_length: unreachable goals
# ---------------------------------------------------------------------------

def test_unreachable_goal_returns_inf():
    nodes, length_by_edge = _build([("S", "A", 1)], extra=["G"])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == math.inf


def test_isolated_start_returns_inf():
    nodes, length_by_edge = _build([], extra=["S", "G"])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == math.inf


def test_goal_reachable_only_backwards_returns_inf():
    nodes, length_by_edge = _build([("G", "S", 1)])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == math.inf


# ---------------------------------------------------------------------------
# shortest_path_length: error conditions
# ---------------------------------------------------------------------------

def test_missing_edge_length_raises_keyerror():
    nodes, length_by_edge = _build([("S", "A", 1), ("A", "G", 1)])
    del length_by_edge[(nodes["S"], nodes["A"])]
    with pytest.raises(KeyError):
        shortest_path_length(length_by_edge, nodes["S"], nodes["G"])


def test_missing_edge_back_to_visited_node_is_not_looked_up():
    # A->S has no length entry, but S is visited when A is expanded,
    # so the missing entry must never be requested.
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("A", "S", 1),
        ("A", "G", 1),
    ])
    del length_by_edge[(nodes["A"], nodes["S"])]
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 2


# ---------------------------------------------------------------------------
# shortest_path_length: structural cases
# ---------------------------------------------------------------------------

def test_self_loop_is_ignored():
    nodes, length_by_edge = _build([("S", "S", 5), ("S", "G", 3)])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 3


def test_cycle_does_not_loop_forever():
    nodes, length_by_edge = _build([
        ("A", "B", 1),
        ("B", "A", 1),
        ("B", "G", 1),
    ])
    assert shortest_path_length(length_by_edge, nodes["A"], nodes["G"]) == 2


def test_more_hops_with_smaller_total_wins():
    nodes, length_by_edge = _build([
        ("S", "G", 10),
        ("S", "A", 1),
        ("A", "G", 2),
    ])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 3


def test_relaxation_through_intermediate_node():
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("S", "B", 5),
        ("A", "B", 1),
        ("B", "G", 1),
    ])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 3


def test_three_alternative_routes_pick_cheapest():
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("S", "B", 2),
        ("S", "C", 3),
        ("A", "G", 10),
        ("B", "G", 7),
        ("C", "G", 1),
    ])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 4


def test_tied_routes_return_common_distance():
    nodes, length_by_edge = _build([
        ("S", "A", 2),
        ("S", "B", 2),
        ("A", "G", 1),
        ("B", "G", 1),
    ])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 3


def test_goal_behind_unreachable_branch_still_found():
    nodes, length_by_edge = _build([
        ("S", "X", 1),
        ("X", "Y", 1),
        ("S", "G", 4),
    ], extra=["Z"])
    assert shortest_path_length(length_by_edge, nodes["S"], nodes["G"]) == 4


def test_does_not_mutate_length_by_edge():
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("S", "B", 5),
        ("A", "B", 1),
        ("B", "G", 1),
    ])
    before = dict(length_by_edge)
    shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    assert length_by_edge == before


def test_does_not_mutate_successor_lists():
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("A", "G", 1),
    ])
    before = {name: list(n.successors) for name, n in nodes.items()}
    shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    after = {name: list(n.successors) for name, n in nodes.items()}
    assert after == before


def test_repeated_calls_return_same_result():
    nodes, length_by_edge = _build([
        ("S", "A", 1),
        ("S", "B", 2),
        ("S", "C", 3),
        ("A", "G", 10),
        ("B", "G", 7),
        ("C", "G", 1),
    ])
    first = shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    second = shortest_path_length(length_by_edge, nodes["S"], nodes["G"])
    assert first == second == 4


# ---------------------------------------------------------------------------
# shortest_path_length: agreement with a reference all-pairs computation
# ---------------------------------------------------------------------------

_DAG_NAMES = [f"v{i}" for i in range(8)]
_DAG_EDGES = [
    (_DAG_NAMES[i], _DAG_NAMES[j], ((i * 7 + j * 3) % 5) + 1)
    for i in range(8)
    for j in range(8)
    if i < j and (i + j) % 3 != 0
]


@pytest.mark.parametrize("start_idx", range(8))
@pytest.mark.parametrize("goal_idx", range(8))
def test_matches_floyd_warshall_on_fixed_dag(start_idx, goal_idx):
    nodes, length_by_edge = _build(_DAG_EDGES, extra=_DAG_NAMES)
    expected = _floyd_warshall(_DAG_NAMES, _DAG_EDGES)[start_idx][goal_idx]
    result = shortest_path_length(
        length_by_edge,
        nodes[_DAG_NAMES[start_idx]],
        nodes[_DAG_NAMES[goal_idx]],
    )
    assert result == expected


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

def test_get_on_empty_heap_returns_zero():
    assert get([], "a") == 0


def test_get_returns_distance_of_matching_node():
    assert get([(4, "a"), (9, "b")], "b") == 9


def test_get_returns_distance_of_first_entry():
    assert get([(4, "a"), (9, "b")], "a") == 4


def test_get_missing_node_returns_zero():
    assert get([(4, "a")], "z") == 0


def test_get_does_not_modify_heap():
    heap = [(1, "a"), (5, "b")]
    get(heap, "b")
    assert heap == [(1, "a"), (5, "b")]


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_adds_entry():
    heap = []
    result = insert_or_update(heap, (5, "a"))
    assert result is None
    assert heap == [(5, "a")]


def test_insert_new_node_appends_when_larger_than_root():
    heap = [(1, "a"), (5, "b")]
    insert_or_update(heap, (4, "c"))
    assert heap == [(1, "a"), (5, "b"), (4, "c")]


def test_insert_new_node_smaller_than_root_becomes_root():
    heap = [(3, "a"), (5, "b")]
    insert_or_update(heap, (1, "c"))
    assert len(heap) == 3
    assert heap[0] == (1, "c")


def test_update_root_replaces_its_distance():
    heap = [(1, "a"), (5, "b")]
    result = insert_or_update(heap, (0.5, "a"))
    assert result is None
    assert heap == [(0.5, "a"), (5, "b")]


def test_update_non_root_replaces_in_place():
    heap = [(1, "a"), (5, "b"), (7, "c")]
    insert_or_update(heap, (6, "c"))
    assert heap == [(1, "a"), (5, "b"), (6, "c")]


def test_update_does_not_duplicate_node():
    heap = [(1, "a"), (5, "b"), (7, "c")]
    insert_or_update(heap, (3, "b"))
    assert len(heap) == 3
    assert sum(1 for _, n in heap if n == "b") == 1


def test_insert_then_get_returns_inserted_distance():
    heap = []
    insert_or_update(heap, (3, "x"))
    assert get(heap, "x") == 3


def test_update_then_get_returns_new_distance():
    heap = [(5, "a")]
    insert_or_update(heap, (2, "a"))
    assert get(heap, "a") == 2
    assert len(heap) == 1


@pytest.mark.parametrize("new_dist", [0, 1, 2.5])
def test_update_returns_none_for_any_distance(new_dist):
    heap = [(4, "a")]
    assert insert_or_update(heap, (new_dist, "a")) is None
    assert get(heap, "a") == new_dist

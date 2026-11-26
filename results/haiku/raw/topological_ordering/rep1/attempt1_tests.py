import random

import pytest

from node import Node
from topological_ordering import topological_ordering


def make_nodes(n):
    """Create n independent nodes with fresh (non-shared) edge lists."""
    return [Node(value=i, incoming_nodes=[], outgoing_nodes=[]) for i in range(n)]


def link(src, dst):
    """Add a directed edge src -> dst, keeping both adjacency lists in sync."""
    src.outgoing_nodes.append(dst)
    dst.incoming_nodes.append(src)


def values(nodes):
    return [n.value for n in nodes]


# ---------------------------------------------------------------------------
# Normal cases
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert topological_ordering([]) == []


def test_single_isolated_node():
    (a,) = make_nodes(1)
    assert topological_ordering([a]) == [a]


def test_isolated_nodes_keep_input_order():
    a, b, c = make_nodes(3)
    assert topological_ordering([c, a, b]) == [c, a, b]


def test_chain_in_forward_order():
    a, b, c = make_nodes(3)
    link(a, b)
    link(b, c)
    assert topological_ordering([a, b, c]) == [a, b, c]


def test_chain_given_reversed_input_still_orders_correctly():
    a, b, c = make_nodes(3)
    link(a, b)
    link(b, c)
    assert topological_ordering([c, b, a]) == [a, b, c]


def test_diamond_exact_order():
    a, b, c, d = make_nodes(4)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    assert values(topological_ordering([a, b, c, d])) == [0, 1, 2, 3]


def test_join_node_waits_for_all_predecessors():
    # Edge order is arranged so c is examined while b is still unplaced.
    a, b, c = make_nodes(3)
    link(a, c)
    link(a, b)
    link(b, c)
    assert topological_ordering([a, b, c]) == [a, b, c]


def test_multiple_roots_feeding_one_join():
    a, b, c = make_nodes(3)
    link(a, c)
    link(b, c)
    assert topological_ordering([a, b, c]) == [a, b, c]


def test_two_disconnected_chains_exact_order():
    a, b, c, d = make_nodes(4)
    link(a, b)
    link(c, d)
    assert topological_ordering([a, c, b, d]) == [a, c, b, d]


def test_duplicate_edge_does_not_duplicate_target_node():
    a, b = make_nodes(2)
    link(a, b)
    link(a, b)
    assert topological_ordering([a, b]) == [a, b]


def test_fan_out_from_single_root():
    nodes = make_nodes(201)
    root = nodes[0]
    leaves = nodes[1:]
    for leaf in leaves:
        link(root, leaf)
    result = topological_ordering(nodes)
    assert values(result) == list(range(201))


def test_long_chain_exact_order():
    nodes = make_nodes(200)
    for i in range(199):
        link(nodes[i], nodes[i + 1])
    assert values(topological_ordering(list(reversed(nodes)))) == list(range(200))


# ---------------------------------------------------------------------------
# Parametrized small graphs with exact expected values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n_nodes, edges, input_order, expected",
    [
        (1, [], [0], [0]),
        (2, [], [1, 0], [1, 0]),
        (2, [(0, 1)], [1, 0], [0, 1]),
        (2, [(1, 0)], [0, 1], [1, 0]),
        (3, [(0, 1), (1, 2)], [2, 1, 0], [0, 1, 2]),
        (3, [(2, 0)], [0, 1, 2], [1, 2, 0]),
        (4, [(0, 1), (2, 3)], [0, 2, 1, 3], [0, 2, 1, 3]),
    ],
)
def test_small_graphs_exact_order(n_nodes, edges, input_order, expected):
    nodes = make_nodes(n_nodes)
    for src, dst in edges:
        link(nodes[src], nodes[dst])
    ordered = topological_ordering([nodes[i] for i in input_order])
    assert values(ordered) == expected


# ---------------------------------------------------------------------------
# Identity, purity, and non-mutation
# ---------------------------------------------------------------------------

def test_result_contains_the_same_node_objects():
    a, b, c = make_nodes(3)
    link(a, b)
    link(b, c)
    result = topological_ordering([a, b, c])
    assert len(result) == 3
    assert result[0] is a
    assert result[1] is b
    assert result[2] is c


def test_input_list_is_not_mutated():
    a, b, c, d = make_nodes(4)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    nodes = [d, c, b, a]
    snapshot = list(nodes)
    topological_ordering(nodes)
    assert nodes == snapshot


def test_edge_lists_are_not_mutated():
    a, b, c = make_nodes(3)
    link(a, b)
    link(b, c)
    before = [(list(n.incoming_nodes), list(n.outgoing_nodes)) for n in (a, b, c)]
    topological_ordering([a, b, c])
    after = [(list(n.incoming_nodes), list(n.outgoing_nodes)) for n in (a, b, c)]
    assert before == after


def test_repeated_calls_give_identical_results():
    a, b, c, d = make_nodes(4)
    link(a, b)
    link(a, c)
    link(b, d)
    link(c, d)
    first = topological_ordering([a, b, c, d])
    second = topological_ordering([a, b, c, d])
    assert first == second


# ---------------------------------------------------------------------------
# Property-style checks on seeded random DAGs
# ---------------------------------------------------------------------------

def build_random_dag(seed, size=25, density=0.15):
    rng = random.Random(seed)
    nodes = make_nodes(size)
    # Edges only go from lower to higher index, guaranteeing acyclicity.
    for i in range(size):
        for j in range(i + 1, size):
            if rng.random() < density:
                link(nodes[i], nodes[j])
    shuffled = nodes[:]
    rng.shuffle(shuffled)
    return nodes, shuffled


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 42])
def test_random_dag_contains_every_node_exactly_once(seed):
    nodes, shuffled = build_random_dag(seed)
    result = topological_ordering(shuffled)
    assert sorted(values(result)) == list(range(len(nodes)))


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 42])
def test_random_dag_every_node_precedes_its_successors(seed):
    nodes, shuffled = build_random_dag(seed)
    result = topological_ordering(shuffled)
    position = {id(n): idx for idx, n in enumerate(result)}
    for u in nodes:
        for v in u.outgoing_nodes:
            assert position[id(u)] < position[id(v)], (
                f"edge {u.value}->{v.value} violated: "
                f"{position[id(u)]} !< {position[id(v)]}"
            )


@pytest.mark.parametrize("seed", [7, 8, 9])
def test_random_dag_result_is_deterministic_for_same_input(seed):
    _, shuffled = build_random_dag(seed)
    assert values(topological_ordering(shuffled)) == values(
        topological_ordering(shuffled)
    )


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_ordering(None)


def test_non_iterable_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_ordering(42)


def test_objects_without_edge_attributes_raise_attribute_error():
    with pytest.raises(AttributeError):
        topological_ordering([object()])

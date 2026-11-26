import random

import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


# ---------- helpers ----------

def make_nodes(values):
    """Build a chain of Node objects from values; return the list of nodes in order."""
    nodes = [Node(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    return nodes


def head_of(nodes):
    return nodes[0] if nodes else None


def walk(head, limit=100_000):
    """Return the list of node objects reachable from head, in order."""
    out = []
    cur = head
    while cur is not None:
        if len(out) >= limit:
            raise AssertionError("list appears cyclic or unexpectedly long")
        out.append(cur)
        cur = cur.successor
    return out


def values_of(head):
    return [n.value for n in walk(head)]


# ---------- empty and single-node cases ----------

def test_none_input_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    n = Node("only")
    result = reverse_linked_list(n)
    assert result is n


def test_single_node_successor_remains_none():
    n = Node(42)
    reverse_linked_list(n)
    assert n.successor is None


def test_single_node_value_unchanged():
    n = Node("x")
    reverse_linked_list(n)
    assert n.value == "x"


# ---------- two and three node cases ----------

def test_two_nodes_are_swapped():
    nodes = make_nodes([1, 2])
    result = reverse_linked_list(nodes[0])
    assert result is nodes[1]
    assert values_of(result) == [2, 1]


def test_three_nodes_exact_order():
    nodes = make_nodes([1, 2, 3])
    result = reverse_linked_list(nodes[0])
    assert result is nodes[2]
    assert values_of(result) == [3, 2, 1]


def test_three_nodes_exact_pointers():
    a, b, c = make_nodes([1, 2, 3])
    result = reverse_linked_list(a)
    assert result is c
    assert c.successor is b
    assert b.successor is a
    assert a.successor is None


# ---------- parametrized lengths ----------

@pytest.mark.parametrize("length", list(range(1, 16)))
def test_reversal_values_for_various_lengths(length):
    values = list(range(length))
    nodes = make_nodes(values)
    result = reverse_linked_list(head_of(nodes))
    assert values_of(result) == list(reversed(values))


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 10, 50])
def test_returned_chain_has_exact_length(length):
    nodes = make_nodes(list(range(length)))
    result = reverse_linked_list(head_of(nodes))
    assert len(walk(result)) == length


# ---------- value type and content edge cases ----------

@pytest.mark.parametrize(
    "values",
    [
        [0, 0, 0],
        [-1, 0, 1],
        ["a", "b", "c", "d"],
        [None, None, 1],
        [1, None, 2, None],
        ["", 0, False, None],
        [1.5, 2.5, 3.5],
        [1, 1, 2, 2, 1, 1],
        [[1], [2, 3], {"k": "v"}],
    ],
)
def test_values_reversed_for_varied_content(values):
    nodes = make_nodes(values)
    result = reverse_linked_list(head_of(nodes))
    assert values_of(result) == list(reversed(values))


def test_falsy_values_are_preserved():
    nodes = make_nodes([0, "", False, None])
    result = reverse_linked_list(nodes[0])
    assert values_of(result) == [None, False, "", 0]


def test_values_are_not_modified():
    values = ["alpha", "beta", "gamma"]
    nodes = make_nodes(values)
    reverse_linked_list(nodes[0])
    assert [n.value for n in nodes] == values


# ---------- identity and in-place behavior ----------

def test_returns_same_node_objects_in_reverse_order():
    nodes = make_nodes(list(range(6)))
    result = reverse_linked_list(nodes[0])
    assert walk(result) == list(reversed(nodes))


def test_no_nodes_lost_or_duplicated():
    nodes = make_nodes(list(range(8)))
    original_ids = {id(n) for n in nodes}
    result = reverse_linked_list(nodes[0])
    reached = walk(result)
    assert len(reached) == len(nodes)
    assert {id(n) for n in reached} == original_ids


def test_new_head_is_old_tail():
    nodes = make_nodes([10, 20, 30, 40])
    result = reverse_linked_list(nodes[0])
    assert result is nodes[-1]


def test_old_head_becomes_tail():
    nodes = make_nodes([10, 20, 30])
    reverse_linked_list(nodes[0])
    assert nodes[0].successor is None


def test_head_changes_when_length_greater_than_one():
    nodes = make_nodes([1, 2, 3, 4])
    result = reverse_linked_list(nodes[0])
    assert result is not nodes[0]


def test_every_successor_pointer_is_reversed():
    nodes = make_nodes(list(range(7)))
    reverse_linked_list(nodes[0])
    # For each original edge a -> b, the new pointer must be b -> a.
    for a, b in zip(nodes, nodes[1:]):
        assert b.successor is a
    assert nodes[0].successor is None


def test_reversed_chain_terminates_with_none():
    nodes = make_nodes([5, 6, 7])
    result = reverse_linked_list(nodes[0])
    last = walk(result)[-1]
    assert last.successor is None


# ---------- idempotence and round-trip ----------

def test_double_reversal_restores_original_order():
    nodes = make_nodes(list(range(9)))
    once = reverse_linked_list(nodes[0])
    twice = reverse_linked_list(once)
    assert twice is nodes[0]
    assert walk(twice) == nodes


def test_double_reversal_restores_values():
    values = ["p", "q", "r", "s"]
    nodes = make_nodes(values)
    twice = reverse_linked_list(reverse_linked_list(nodes[0]))
    assert values_of(twice) == values


def test_triple_reversal_equals_single():
    nodes = make_nodes([1, 2, 3, 4, 5])
    single_nodes = make_nodes([1, 2, 3, 4, 5])
    r1 = reverse_linked_list(reverse_linked_list(reverse_linked_list(nodes[0])))
    r_single = reverse_linked_list(single_nodes[0])
    assert values_of(r1) == values_of(r_single)


# ---------- larger and randomized inputs ----------

def test_large_list_reversal():
    n = 10_000
    nodes = make_nodes(list(range(n)))
    result = reverse_linked_list(nodes[0])
    assert result is nodes[-1]
    assert values_of(result) == list(range(n - 1, -1, -1))


@pytest.mark.parametrize("seed", [1, 42, 1234])
def test_random_values_with_fixed_seed(seed):
    rng = random.Random(seed)
    values = [rng.randint(-1000, 1000) for _ in range(rng.randint(1, 200))]
    nodes = make_nodes(values)
    result = reverse_linked_list(head_of(nodes))
    assert values_of(result) == list(reversed(values))


# ---------- error conditions ----------

@pytest.mark.parametrize("bad_input", [5, "abc", 3.14, object()])
def test_non_node_input_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        reverse_linked_list(bad_input)


def test_non_node_mid_list_raises_attribute_error():
    a = Node(1)
    b = Node(2)
    a.successor = b
    b.successor = 99  # not a node and not None
    with pytest.raises(AttributeError):
        reverse_linked_list(a)

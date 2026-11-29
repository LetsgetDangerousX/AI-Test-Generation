import time

import pytest

from node import Node
from detect_cycle import detect_cycle


def build_chain(n):
    """Return a list of n nodes linked head-to-tail with no cycle."""
    nodes = [Node(value=i) for i in range(n)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    return nodes


def close_cycle(nodes, target_index):
    """Point the last node's successor back to nodes[target_index]."""
    nodes[-1].successor = nodes[target_index]
    return nodes


# --- Empty and trivial inputs -------------------------------------------------

def test_none_head_is_not_cyclic():
    assert detect_cycle(None) is False


def test_single_node_without_successor_is_not_cyclic():
    head = Node(value="a")
    assert detect_cycle(head) is False


def test_two_node_acyclic_list_is_not_cyclic():
    nodes = build_chain(2)
    assert detect_cycle(nodes[0]) is False


def test_self_loop_is_cyclic():
    head = Node(value="a")
    head.successor = head
    assert detect_cycle(head) is True


def test_two_node_cycle_back_to_head_is_cyclic():
    nodes = close_cycle(build_chain(2), 0)
    assert detect_cycle(nodes[0]) is True


# --- Acyclic lists of many lengths --------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 17, 100, 101, 1000])
def test_acyclic_chain_is_not_cyclic(n):
    nodes = build_chain(n)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("n", [2, 3, 4, 5, 10, 99, 100])
def test_acyclic_chain_entered_from_middle_is_not_cyclic(n):
    nodes = build_chain(n)
    assert detect_cycle(nodes[n // 2]) is False


# --- Cycles back to the head for many lengths --------------------------------

@pytest.mark.parametrize("n", list(range(1, 51)))
def test_chain_closed_to_head_is_cyclic(n):
    nodes = close_cycle(build_chain(n), 0)
    assert detect_cycle(nodes[0]) is True


# --- Exhaustive tail/cycle combinations ---------------------------------------

@pytest.mark.parametrize("tail_len", range(0, 8))
@pytest.mark.parametrize("cycle_len", range(1, 8))
def test_tail_and_cycle_combinations_are_cyclic(tail_len, cycle_len):
    total = tail_len + cycle_len
    nodes = close_cycle(build_chain(total), tail_len)
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("tail_len", range(0, 8))
@pytest.mark.parametrize("cycle_len", range(1, 8))
def test_same_shape_without_closing_edge_is_not_cyclic(tail_len, cycle_len):
    total = tail_len + cycle_len
    nodes = build_chain(total)
    assert detect_cycle(nodes[0]) is False


# --- Every possible re-entry point in a fixed-size list ----------------------

@pytest.mark.parametrize("target", range(6))
def test_cycle_entry_point_at_each_index_is_detected(target):
    nodes = close_cycle(build_chain(6), target)
    assert detect_cycle(nodes[0]) is True


# --- Boundary and structural cases -------------------------------------------

def test_cycle_at_tail_end_with_long_tail():
    nodes = close_cycle(build_chain(1000), 500)
    assert detect_cycle(nodes[0]) is True


def test_cycle_of_length_two_after_long_tail():
    nodes = close_cycle(build_chain(501), 499)
    assert detect_cycle(nodes[0]) is True


def test_cycle_only_reachable_from_later_node_head_is_not_in_cycle():
    # head -> a -> b -> c -> b ; head itself is not on the cycle but is cyclic-reachable
    nodes = close_cycle(build_chain(4), 1)
    assert detect_cycle(nodes[0]) is True


def test_last_node_with_no_successor_in_long_chain_is_not_cyclic():
    nodes = build_chain(200)
    nodes[-1].successor = None
    assert detect_cycle(nodes[0]) is False


def test_two_independent_lists_do_not_interfere():
    cyclic = close_cycle(build_chain(5), 2)
    acyclic = build_chain(5)
    assert detect_cycle(cyclic[0]) is True
    assert detect_cycle(acyclic[0]) is False
    # Re-check to ensure no hidden state between calls
    assert detect_cycle(cyclic[0]) is True
    assert detect_cycle(acyclic[0]) is False


# --- Return type and idempotence ---------------------------------------------

def test_return_value_is_bool_for_cyclic_input():
    nodes = close_cycle(build_chain(3), 0)
    result = detect_cycle(nodes[0])
    assert isinstance(result, bool)
    assert result is True


def test_return_value_is_bool_for_acyclic_input():
    nodes = build_chain(3)
    result = detect_cycle(nodes[0])
    assert isinstance(result, bool)
    assert result is False


def test_repeated_calls_give_same_result():
    nodes = close_cycle(build_chain(10), 4)
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [True] * 5


# --- Non-mutation -------------------------------------------------------------

def test_cyclic_list_structure_is_not_modified():
    nodes = close_cycle(build_chain(6), 2)
    before = [n.successor for n in nodes]
    detect_cycle(nodes[0])
    after = [n.successor for n in nodes]
    assert all(b is a for b, a in zip(before, after))


def test_acyclic_list_structure_is_not_modified():
    nodes = build_chain(6)
    before = [n.successor for n in nodes]
    detect_cycle(nodes[0])
    after = [n.successor for n in nodes]
    assert all(b is a for b, a in zip(before, after))


def test_values_are_not_modified():
    nodes = close_cycle(build_chain(4), 1)
    values_before = [n.value for n in nodes]
    detect_cycle(nodes[0])
    assert [n.value for n in nodes] == values_before


# --- Error conditions ---------------------------------------------------------

@pytest.mark.parametrize("bad_input", [0, 42, "abc", object()])
def test_non_node_input_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        detect_cycle(bad_input)


# --- Performance --------------------------------------------------------------

def test_large_cyclic_list_completes_quickly():
    nodes = close_cycle(build_chain(10000), 0)
    start = time.perf_counter()
    result = detect_cycle(nodes[0])
    elapsed = time.perf_counter() - start
    assert result is True
    assert elapsed < 2.0


def test_large_acyclic_list_completes_quickly():
    nodes = build_chain(10000)
    start = time.perf_counter()
    result = detect_cycle(nodes[0])
    elapsed = time.perf_counter() - start
    assert result is False
    assert elapsed < 2.0

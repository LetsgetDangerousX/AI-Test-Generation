import threading

import pytest

from detect_cycle import detect_cycle
from node import Node


def build_chain(n):
    """Return a list of n nodes linked head-to-tail with no cycle."""
    nodes = [Node(i) for i in range(n)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    return nodes


def run_with_timeout(func, arg, timeout=2.0):
    """Run func(arg) in a daemon thread and fail if it does not finish in time."""
    box = {}

    def target():
        box["value"] = func(arg)

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(timeout)
    assert not worker.is_alive(), "detect_cycle did not terminate"
    return box["value"]


# ---------------------------------------------------------------------------
# Empty and single-node inputs
# ---------------------------------------------------------------------------

def test_none_head_returns_false():
    assert detect_cycle(None) is False


def test_single_node_without_successor_returns_false():
    assert detect_cycle(Node("only")) is False


def test_single_node_self_loop_returns_true():
    n = Node("loop")
    n.successor = n
    assert detect_cycle(n) is True


# ---------------------------------------------------------------------------
# Acyclic lists
# ---------------------------------------------------------------------------

def test_two_node_linear_list_returns_false():
    nodes = build_chain(2)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", list(range(1, 31)))
def test_linear_list_of_each_length_returns_false(length):
    nodes = build_chain(length)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", [2, 4, 6, 8, 10, 16, 32, 64])
def test_even_length_linear_list_returns_false(length):
    # Even-length lists are where the hare reaches None on the final jump.
    nodes = build_chain(length)
    assert detect_cycle(nodes[0]) is False


@pytest.mark.parametrize("length", [3, 5, 7, 9, 11, 17, 33, 65])
def test_odd_length_linear_list_returns_false(length):
    nodes = build_chain(length)
    assert detect_cycle(nodes[0]) is False


def test_starting_from_middle_of_linear_list_returns_false():
    nodes = build_chain(7)
    assert detect_cycle(nodes[3]) is False


def test_start_from_last_node_returns_false():
    nodes = build_chain(5)
    assert detect_cycle(nodes[-1]) is False


def test_equal_values_without_cycle_returns_false():
    # Identity, not value equality, must decide cycles.
    nodes = [Node(1) for _ in range(6)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    assert detect_cycle(nodes[0]) is False


def test_none_values_without_cycle_returns_false():
    nodes = [Node() for _ in range(4)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    assert detect_cycle(nodes[0]) is False


def test_disconnected_cycle_not_reachable_from_head_returns_false():
    head_chain = build_chain(4)
    a = Node("a")
    b = Node("b")
    a.successor = b
    b.successor = a
    assert detect_cycle(head_chain[0]) is False
    assert detect_cycle(a) is True


# ---------------------------------------------------------------------------
# Cyclic lists: tail length x cycle length
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("tail", range(0, 6))
@pytest.mark.parametrize("cycle_len", range(1, 9))
def test_lasso_shape_returns_true(tail, cycle_len):
    nodes = build_chain(tail + cycle_len)
    nodes[-1].successor = nodes[tail]
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("cycle_len", range(2, 8))
def test_pure_cycle_with_head_on_cycle_returns_true(cycle_len):
    nodes = build_chain(cycle_len)
    nodes[-1].successor = nodes[0]
    assert detect_cycle(nodes[0]) is True


@pytest.mark.parametrize("target", range(0, 10))
def test_cycle_back_to_each_position_returns_true(target):
    nodes = build_chain(10)
    nodes[-1].successor = nodes[target]
    assert detect_cycle(nodes[0]) is True


def test_two_node_cycle_returns_true():
    a = Node("a")
    b = Node("b")
    a.successor = b
    b.successor = a
    assert detect_cycle(a) is True


def test_cycle_detected_when_head_is_inside_cycle_from_non_head_node():
    nodes = build_chain(5)
    nodes[-1].successor = nodes[2]
    assert detect_cycle(nodes[2]) is True


def test_two_heads_into_same_cycle_both_return_true():
    nodes = build_chain(6)
    nodes[-1].successor = nodes[2]
    assert detect_cycle(nodes[0]) is True
    assert detect_cycle(nodes[2]) is True


def test_equal_values_with_cycle_returns_true():
    nodes = [Node(7) for _ in range(5)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    nodes[-1].successor = nodes[1]
    assert detect_cycle(nodes[0]) is True


def test_self_loop_at_end_of_tail_returns_true():
    nodes = build_chain(4)
    nodes[-1].successor = nodes[-1]
    assert detect_cycle(nodes[0]) is True


# ---------------------------------------------------------------------------
# Larger inputs (still fast)
# ---------------------------------------------------------------------------

def test_long_acyclic_list_returns_false():
    nodes = build_chain(10_000)
    assert detect_cycle(nodes[0]) is False


def test_long_acyclic_odd_list_returns_false():
    nodes = build_chain(10_001)
    assert detect_cycle(nodes[0]) is False


def test_long_pure_cycle_returns_true():
    nodes = build_chain(10_001)
    nodes[-1].successor = nodes[0]
    assert detect_cycle(nodes[0]) is True


def test_long_tail_with_cycle_at_end_returns_true():
    nodes = build_chain(10_000)
    nodes[-1].successor = nodes[-2]
    assert detect_cycle(nodes[0]) is True


def test_long_tail_with_short_cycle_returns_true():
    nodes = build_chain(5_000)
    nodes[-1].successor = nodes[4_990]
    assert detect_cycle(nodes[0]) is True


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_returns_exact_bool_type_for_acyclic():
    result = detect_cycle(build_chain(3)[0])
    assert type(result) is bool
    assert result is False


def test_returns_exact_bool_type_for_cyclic():
    nodes = build_chain(3)
    nodes[-1].successor = nodes[0]
    result = detect_cycle(nodes[0])
    assert type(result) is bool
    assert result is True


def test_repeated_calls_give_same_result_acyclic():
    nodes = build_chain(8)
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [False] * 5


def test_repeated_calls_give_same_result_cyclic():
    nodes = build_chain(8)
    nodes[-1].successor = nodes[3]
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [True] * 5


def test_does_not_modify_successor_pointers_acyclic():
    nodes = build_chain(6)
    before = [n.successor for n in nodes]
    detect_cycle(nodes[0])
    after = [n.successor for n in nodes]
    assert all(x is y for x, y in zip(before, after))
    assert nodes[-1].successor is None


def test_does_not_modify_successor_pointers_cyclic():
    nodes = build_chain(6)
    nodes[-1].successor = nodes[2]
    before = [n.successor for n in nodes]
    detect_cycle(nodes[0])
    after = [n.successor for n in nodes]
    assert all(x is y for x, y in zip(before, after))


def test_does_not_modify_node_values():
    nodes = build_chain(5)
    nodes[-1].successor = nodes[1]
    values_before = [n.value for n in nodes]
    detect_cycle(nodes[0])
    assert [n.value for n in nodes] == values_before


def test_terminates_on_acyclic_list_within_time():
    nodes = build_chain(1_000)
    assert run_with_timeout(detect_cycle, nodes[0]) is False


def test_terminates_on_cyclic_list_within_time():
    nodes = build_chain(1_000)
    nodes[-1].successor = nodes[500]
    assert run_with_timeout(detect_cycle, nodes[0]) is True


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5])
def test_small_inputs_terminate_within_time(length):
    nodes = build_chain(length)
    assert run_with_timeout(detect_cycle, nodes[0]) is False

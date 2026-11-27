import pytest

from node import Node
from detect_cycle import detect_cycle


def build_chain(n):
    """Return a list of n nodes linked head-to-tail with no cycle."""
    nodes = [Node(value=i) for i in range(n)]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    return nodes


def build_rho(tail, cycle_len):
    """Return nodes forming a tail of `tail` nodes leading into a cycle of
    `cycle_len` nodes. The last node of the cycle points back to the first
    cycle node. With cycle_len == 0 the result is a plain chain."""
    total = tail + cycle_len
    nodes = build_chain(total)
    if cycle_len > 0:
        nodes[-1].successor = nodes[tail]
    return nodes


def head_of(nodes):
    return nodes[0] if nodes else None


def snapshot_successors(nodes):
    return [(id(n), id(n.successor) if n.successor is not None else None) for n in nodes]


# ---------- empty and trivial inputs ----------

def test_none_input_returns_false():
    assert detect_cycle(None) is False


def test_single_node_without_successor_returns_false():
    assert detect_cycle(Node(value="a")) is False


def test_two_node_chain_returns_false():
    nodes = build_chain(2)
    assert detect_cycle(nodes[0]) is False


def test_return_type_is_exact_bool_for_false():
    result = detect_cycle(Node(value=1))
    assert result is False


def test_return_type_is_exact_bool_for_true():
    n = Node(value=1)
    n.successor = n
    result = detect_cycle(n)
    assert result is True


# ---------- acyclic lists ----------

@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 31, 100, 1000])
def test_acyclic_chain_of_various_lengths_returns_false(length):
    nodes = build_chain(length)
    assert detect_cycle(head_of(nodes)) is False


def test_long_acyclic_chain_returns_false():
    nodes = build_chain(10000)
    assert detect_cycle(nodes[0]) is False


def test_head_in_middle_of_chain_has_no_cycle_from_head():
    nodes = build_chain(5)
    assert detect_cycle(nodes[2]) is False


def test_node_pointing_to_unlinked_terminal_node_returns_false():
    a = Node(value="a")
    b = Node(value="b")
    a.successor = b
    assert detect_cycle(a) is False


# ---------- simple cycles starting at head ----------

def test_self_loop_returns_true():
    n = Node(value="x")
    n.successor = n
    assert detect_cycle(n) is True


@pytest.mark.parametrize("cycle_len", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 50, 101])
def test_pure_cycle_of_various_lengths_returns_true(cycle_len):
    nodes = build_rho(0, cycle_len)
    assert detect_cycle(nodes[0]) is True


def test_two_node_cycle_returns_true():
    a = Node(value="a")
    b = Node(value="b")
    a.successor = b
    b.successor = a
    assert detect_cycle(a) is True


def test_three_node_cycle_returns_true():
    a, b, c = Node(value=1), Node(value=2), Node(value=3)
    a.successor = b
    b.successor = c
    c.successor = a
    assert detect_cycle(a) is True


# ---------- tail followed by cycle (rho shape) ----------

@pytest.mark.parametrize("tail", range(0, 6))
@pytest.mark.parametrize("cycle_len", range(1, 8))
def test_tail_then_cycle_returns_true(tail, cycle_len):
    nodes = build_rho(tail, cycle_len)
    assert detect_cycle(nodes[0]) is True


def test_long_tail_then_short_cycle_returns_true():
    nodes = build_rho(500, 3)
    assert detect_cycle(nodes[0]) is True


def test_short_tail_then_long_cycle_returns_true():
    nodes = build_rho(2, 1000)
    assert detect_cycle(nodes[0]) is True


def test_cycle_at_end_of_long_list_returns_true():
    nodes = build_rho(9999, 1)
    assert detect_cycle(nodes[0]) is True


def test_cycle_back_to_head_of_long_list_returns_true():
    nodes = build_rho(0, 10000)
    assert detect_cycle(nodes[0]) is True


# ---------- cycle not reachable from head ----------

def test_cycle_unreachable_from_head_returns_false():
    head = Node(value="head")
    tail_node = Node(value="t")
    head.successor = tail_node
    c1 = Node(value="c1")
    c2 = Node(value="c2")
    c1.successor = c2
    c2.successor = c1
    assert detect_cycle(head) is False


def test_separate_self_loop_not_reachable_returns_false():
    head = Node(value="head")
    other = Node(value="other")
    other.successor = other
    assert detect_cycle(head) is False


def test_head_with_successor_to_self_loop_returns_true():
    head = Node(value="head")
    loop = Node(value="loop")
    loop.successor = loop
    head.successor = loop
    assert detect_cycle(head) is True


# ---------- boundary behaviour around odd and even lengths ----------

@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 8])
def test_chain_with_cycle_back_to_head_for_each_length(length):
    nodes = build_rho(0, length)
    assert detect_cycle(nodes[0]) is True
    chain = build_chain(length)
    assert detect_cycle(chain[0]) is False


@pytest.mark.parametrize("tail", [0, 1, 2, 3])
def test_cycle_entered_at_each_offset_length_three_cycle(tail):
    nodes = build_rho(tail, 3)
    assert detect_cycle(nodes[0]) is True


# ---------- invariants and side effects ----------

def test_does_not_modify_acyclic_list_links():
    nodes = build_chain(20)
    before = snapshot_successors(nodes)
    detect_cycle(nodes[0])
    assert snapshot_successors(nodes) == before


def test_does_not_modify_cyclic_list_links():
    nodes = build_rho(4, 5)
    before = snapshot_successors(nodes)
    detect_cycle(nodes[0])
    assert snapshot_successors(nodes) == before


def test_does_not_modify_node_values():
    nodes = build_rho(3, 4)
    values_before = [n.value for n in nodes]
    detect_cycle(nodes[0])
    assert [n.value for n in nodes] == values_before


def test_repeated_calls_give_same_result_cyclic():
    nodes = build_rho(7, 4)
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [True] * 5


def test_repeated_calls_give_same_result_acyclic():
    nodes = build_chain(7)
    results = [detect_cycle(nodes[0]) for _ in range(5)]
    assert results == [False] * 5


def test_independent_lists_do_not_interfere():
    cyc = build_rho(2, 3)
    chain = build_chain(6)
    assert detect_cycle(cyc[0]) is True
    assert detect_cycle(chain[0]) is False
    assert detect_cycle(cyc[0]) is True
    assert detect_cycle(chain[0]) is False


# ---------- large inputs (performance-sensitive but bounded) ----------

def test_large_cycle_detected_quickly():
    nodes = build_rho(0, 50000)
    assert detect_cycle(nodes[0]) is True


def test_large_tail_with_cycle_detected_quickly():
    nodes = build_rho(30000, 17)
    assert detect_cycle(nodes[0]) is True


# ---------- error conditions ----------

def test_object_without_successor_attribute_raises():
    with pytest.raises(AttributeError):
        detect_cycle(object())


def test_integer_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        detect_cycle(5)

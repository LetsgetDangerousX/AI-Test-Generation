"""Tests for mutant generation, mutant runs, and the mutation score."""

import ast

from test_agent.config.settings import load_settings
from test_agent.evaluation.metrics import compute_metrics
from test_agent.execution.suite_run import SuiteRun, run_mutants
from test_agent.execution.test_runner import Workspace
from test_agent.mutation import generate_mutants

from .fakes import FULL, FakeRunner, outcomes, result

SOURCE = '''LIMIT = 10


def f(a, b):
    if a < b and not a == 0:
        return a + 1
    return b


"""
a + b < c   (module-level text: never mutated)
"""
'''


def test_generates_one_mutant_per_operator_site():
    mutants = generate_mutants(SOURCE, 0, 42)
    kinds = sorted(m.operator for m in mutants)
    assert kinds == ["AOR", "CRP", "CRP", "LCR", "ROR", "ROR", "SDL", "SDL", "UOD"]
    descriptions = {m.description for m in mutants}
    assert {"Lt -> LtE", "And -> Or", "delete not", "Add -> Sub"} <= descriptions
    assert {"0 -> 1", "1 -> 2", "delete return"} <= descriptions


def test_docstrings_are_not_deleted():
    src = 'def g(x):\n    """Doc."""\n    return x\n'
    assert [m.description for m in generate_mutants(src, 0, 1)] == ["delete return"]


def test_mutants_parse_differ_and_leave_module_level_alone():
    original = ast.unparse(ast.parse(SOURCE))
    for m in generate_mutants(SOURCE, 0, 42):
        assert m.source.strip() != original
        ast.parse(m.source)
        assert "LIMIT = 10" in m.source  # module-level constant untouched
        assert "a + b < c" in m.source  # module-level string untouched


def test_sampling_is_capped_and_deterministic():
    a = generate_mutants(SOURCE, 3, 42)
    b = generate_mutants(SOURCE, 3, 42)
    assert len(a) == 3 and [m.source for m in a] == [m.source for m in b]


def test_duplicate_mutants_are_dropped():
    mutants = generate_mutants("def g(x):\n    return x + 0 + 0\n", 0, 1)
    assert len({m.source for m in mutants}) == len(mutants)


def test_run_mutants_kill_survive_and_infra_error():
    valid = ["test_generated.py::a"]

    class Runner(FakeRunner):
        def run(self, workspace, **kw):
            src = workspace.module_source
            if src == "broken":
                return result([], sandbox_error="docker exited 125")
            return result(outcomes(a="failed" if src == "killme" else "passed"))

    runner = Runner(lambda ws: [])
    kills = run_mutants(
        runner,
        lambda src: Workspace("m", src, {}),
        valid,
        {"m1": "killme", "m2": "survivor", "m3": "broken"},
        workers=2,
    )
    assert kills == {"m1": True, "m2": False, "m3": None}


def test_run_mutants_without_valid_tests_kills_nothing():
    runner = FakeRunner(lambda ws: [])
    assert run_mutants(runner, lambda s: None, [], {"m1": "x"}) == {"m1": False}
    assert runner.calls == []


def test_mutation_score_excludes_unmeasured():
    run = SuiteRun(result(outcomes(a="passed")), FULL)
    m = compute_metrics(run, {"m1": True, "m2": False, "m3": None, "m4": True})
    assert (m.mutants_total, m.mutants_killed) == (3, 2)
    assert m.mutation_score == 2 / 3 and m.killed_mutants == ["m1", "m4"]
    assert compute_metrics(run).mutation_score is None


def test_max_mutants_zero_disables():
    assert load_settings({"TEST_AGENT_MAX_MUTANTS": "0"}).max_mutants == 0
    assert load_settings({}).max_mutants == 30

"""Versioned prompt templates for test generation.

Changing any text here changes the experiment, so bump ``PROMPT_VERSION``.
Each version is recorded with every result.
"""

from test_agent.analyzer.code_analyzer import ModuleInfo, describe

PROMPT_VERSION = "v1"

SYSTEM_PROMPT = (
    "You are an expert Python software tester. You write pytest test files. "
    "Reply with exactly one ```python fenced code block that contains a "
    "complete, runnable test file, and nothing else."
)


def _context(
    info: ModuleInfo, spec: str | None, support: dict[str, str], per_test_timeout: int
) -> str:
    names = ", ".join(f.name for f in info.public_functions()) or "..."
    rules = [
        f"Import the code under test with `from {info.module_name} import {names}`.",
        "Use only pytest and the Python standard library.",
        "Do not use the network, do not write files outside pytest's tmp_path, "
        "and do not use randomness without a fixed seed.",
        f"Every test must finish in well under {per_test_timeout} second(s).",
        "Prefer many small, focused tests; pytest.mark.parametrize is fine.",
        "Assert exact expected values. Cover normal cases, edge cases, boundary "
        "values, and error conditions.",
    ]
    for path in support:
        module = path.removesuffix(".py")
        rules.append(
            f"Helper module `{module}` is available (`from {module} import ...`); "
            "its source is shown below."
        )
    sections = [
        f"Write a pytest test file for the Python module `{info.module_name}`. "
        "The tests must pass on this implementation, and they should be strong "
        "enough to catch bugs in a faulty version of it.",
        "Rules:\n" + "\n".join(f"- {r}" for r in rules),
    ]
    if spec:
        sections.append("## Specification\n" + spec)
    sections.append(
        f"## Source of `{info.module_name}.py` (line numbers for reference)\n"
        + info.numbered_code()
    )
    sections.append("## Static analysis\n" + describe(info))
    for path, source in support.items():
        sections.append(f"## Helper module `{path}`\n```python\n{source.rstrip()}\n```")
    return "\n\n".join(sections)


def generation_prompt(
    info: ModuleInfo,
    spec: str | None,
    support: dict[str, str],
    per_test_timeout: int,
) -> str:
    """The first (one-shot) request. Baseline B uses exactly this prompt."""
    return _context(info, spec, support, per_test_timeout)


def revision_prompt(
    info: ModuleInfo,
    spec: str | None,
    support: dict[str, str],
    per_test_timeout: int,
    previous_tests: str,
    feedback: str,
) -> str:
    """A revision request: the same context, the last tests, and feedback."""
    return "\n\n".join(
        [
            _context(info, spec, support, per_test_timeout),
            "## Your previous test file\n```python\n"
            + previous_tests.rstrip()
            + "\n```",
            "## Execution feedback\nThe previous file was run against the "
            "implementation above, which is assumed to be correct. A test that "
            "fails or errors on it has a wrong expectation or misuses the API: "
            "fix it or remove it. Keep the tests that pass. Then add tests that "
            "exercise the uncovered lines and branches listed below.\n\n" + feedback,
            "Return the complete revised test file.",
        ]
    )

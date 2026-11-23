"""Command-line entry point: generate tests for one Python file.

    test-agent generate path/to/module.py [--out tests.py] [--max-revisions 3]
                        [--support path/to/helper.py ...]

Runs the full agent on one file: AST analysis, LLM generation, sandboxed
execution, and revision from the feedback, then writes the final test file.
The experiment itself is run with ``scripts/run_experiment.py``.
"""

import argparse
import sys
from pathlib import Path

from test_agent import __version__
from test_agent.agent.feedback_loop import run_feedback_loop
from test_agent.agent.llm import LLMClient, make_client
from test_agent.analyzer.code_analyzer import analyze_source
from test_agent.config.settings import load_settings
from test_agent.execution.suite_run import run_on_correct
from test_agent.execution.test_runner import SandboxRunner, Workspace


def generate_command(
    args: argparse.Namespace,
    llm: LLMClient | None = None,
    runner: SandboxRunner | None = None,
) -> int:
    settings = load_settings()
    source_path = Path(args.file)
    module = source_path.stem
    source = source_path.read_text()
    support = {Path(p).name: Path(p).read_text() for p in args.support}
    info = analyze_source(source, module)
    runner = runner or SandboxRunner(settings)
    llm = llm or make_client(settings)

    def run_correct(test_files: dict[str, str]):
        return run_on_correct(runner, Workspace(module, source, test_files, support))

    result = run_feedback_loop(
        llm,
        info,
        spec=None,
        support_files=support,
        run_correct=run_correct,
        max_revisions=settings.max_revision_attempts
        if args.max_revisions is None
        else args.max_revisions,
        per_test_timeout=settings.per_test_timeout_seconds,
    )
    for a in result.attempts:
        if a.run is None:
            errors = "; ".join(a.validation.errors)
            print(f"attempt {a.index}: static check failed: {errors}")
            continue
        r, cov = a.run.correct, a.run.coverage
        line, branch = (cov.line_rate, cov.branch_rate) if cov else (0, 0)
        print(
            f"attempt {a.index}: {len(r.passed_ids)}/{len(r.outcomes)} tests pass, "
            f"line {line:.0%}, branch {branch:.0%}"
        )
    out = Path(args.out or f"test_{module}_generated.py")
    out.write_text(result.final.generation.test_source)
    print(f"stopped: {result.stop_reason}. Wrote {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the CLI. Returns a process exit code."""
    parser = argparse.ArgumentParser(
        prog="test-agent", description=__doc__.splitlines()[0]
    )
    parser.add_argument(
        "--version", action="version", version=f"test-agent {__version__}"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="generate pytest tests for one file")
    gen.add_argument("file")
    gen.add_argument("--out")
    gen.add_argument("--max-revisions", type=int)
    gen.add_argument(
        "--support", nargs="*", default=[], help="helper modules to include"
    )
    args = parser.parse_args(argv)
    if args.command == "generate":
        return generate_command(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())

# AGENTS.md: Instructions for AI Coding Assistants

These instructions apply to every AI coding assistant working in this
repository (Claude Code, Codex, Copilot, Cursor, and others). Human
contributors should follow them too.

## Project purpose

This is the CS440 (Introduction to AI) final project for Group 7: an agent that
analyzes Python code with AST, generates pytest tests with an LLM, executes them
in isolation, and refines them using execution feedback.

**Research question:** Does iterative AI-driven test generation improve test
validity, code coverage, and bug detection compared with one-shot LLM test
generation and manually written tests?

The code exists to answer that question fairly. Correct, reproducible
measurements matter more than features.

## Architecture boundaries

Package layout: `src/test_agent/` (src layout, import as `test_agent`).

| Package      | Owns                                    | Must not                                   |
| ------------ | --------------------------------------- | ------------------------------------------ |
| `analyzer`   | Static AST analysis → structured data   | Import or execute the code under analysis  |
| `agent`      | Prompting, LLM calls, feedback loop     | Execute generated code directly            |
| `execution`  | Running tests in an isolated sandbox    | Call the LLM; run code on the host process |
| `evaluation` | Metrics and aggregation                 | Call the LLM; run tests itself             |
| `config`     | Loading and validating settings         | Hold business logic                        |

- Data passes between stages as plain, serializable structures (dataclasses),
  not shared mutable state.
- The LLM provider sits behind a small interface in `agent` so it can be swapped
  and replaced by a deterministic fake in tests.
- All three evaluation approaches (manual, one-shot, iterative) must go through
  the **same** execution and metrics code. Only the way tests are produced may
  differ.
- See [docs/architecture.md](docs/architecture.md) for the full design.

## Python conventions

- Python 3.11+. Use modern syntax (`X | None`, built-in generics).
- Type hints on all public functions. Docstrings on public modules, classes,
  and functions.
- Ruff handles linting and formatting (config in `pyproject.toml`). Code must
  pass `ruff check .` and `ruff format --check .`.
- Prefer the standard library. Keep functions small and side effects explicit.
- Read configuration from `test_agent.config.settings`, never from scattered
  `os.environ` lookups.

## Testing requirements

- **Every new piece of functionality needs tests** in `tests/`.
- Tests must pass with **no API key and no network access**. Use fakes or stubs
  for the LLM.
- Do not write tests that pass trivially or imply that unfinished functionality
  works. A placeholder deserves at most an import check.
- Run `python -m pytest` before reporting work as done. Report failures
  honestly, with the output.

## Security requirements

- **Generated tests are untrusted code.** Never execute them with `exec`,
  `eval`, `importlib`, or a plain `subprocess` call on the host.
- Execution must happen in an isolated environment that supports container
  isolation, restricted filesystem access, disabled networking, resource limits
  (CPU, memory, processes, output), and timeouts.
- The sandbox must not inherit host environment variables, API keys, the home
  directory, or SSH/cloud credentials.
- Never commit secrets. `.env` is git-ignored; only `.env.example` with blank
  placeholders is tracked. Never print or log API keys.

## Development workflow

1. Work on a feature branch (see [docs/development_guide.md](docs/development_guide.md)).
2. Make **small, focused changes.** One component or behaviour per change.
   Do not implement several pipeline stages at once.
3. Add or update tests.
4. Run local validation: `python -m pytest`, `ruff check .`, and
   `ruff format --check .`.
5. Do not commit, push, create branches, or open pull requests unless a human
   explicitly asks you to.

## Research reproducibility

- Record everything that affects a result: model name and version, prompt
  templates, temperature and other sampling parameters, random seeds, maximum
  revision attempts, timeouts, and dependency versions.
- Read seeds and limits from settings and log them with each run's results.
- Store raw per-run outputs in `results/` (or `experiments/`), not just
  aggregates, so analyses can be recomputed.
- Benchmark files in `benchmarks/correct` and `benchmarks/buggy` are
  experimental subjects. Do not reformat, "fix", or edit them unless the task
  is specifically about the benchmark suite. Ruff excludes them on purpose.

## Dependencies

- Avoid unnecessary dependencies. Add one only when the standard library or an
  existing dependency is clearly inadequate, and explain why in the change.
- When adding a dependency, update **both** `pyproject.toml` and
  `requirements.txt`.
- The team chose Claude, called through the Claude Code CLI (`claude -p`, see
  `test_agent.agent.llm`), so the default installation needs no LLM SDK.
  The approved optional `copilot` extra supports local demos only; it does not
  change the team experiment's provider or model. Do not change those defaults
  or add another provider without a team decision.

## Integrity of results and the report

- **Never fabricate experimental results**, metrics, figures, or example
  outputs. Do not present placeholder numbers as real.
- Do not write conclusions or findings that the data in `results/` does not
  support.
- **Do not write the final research report.** AI assistance is prohibited for
  the report under course rules. Architecture and experiment-planning docs are
  fine.

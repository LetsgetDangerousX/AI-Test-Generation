# Architecture

> Status: **implemented.** The section "As built" at the end records the
> concrete choices (Claude CLI, Docker sandbox, QuixBugs) and where each
> component lives.

## Pipeline

```
┌─────────────┐   ┌──────────────┐   ┌───────────────────┐   ┌────────────────┐
│ Source Code │──►│ AST Analyzer │──►│ LLM Test Generator│──►│ Test Validator │
└─────────────┘   └──────────────┘   └───────────────────┘   └───────┬────────┘
                                              ▲                      │
                                              │ revision request     ▼
                                     ┌────────┴───────┐   ┌──────────────────────┐
                                     │ Feedback Loop  │◄──│ Isolated Test Runner │
                                     └────────┬───────┘   └──────────────────────┘
                                              │ final suite + run records
                                              ▼
                                     ┌───────────────────┐
                                     │ Metrics Collector │
                                     └───────────────────┘
```

## Components

### 1. AST Analyzer (`test_agent.analyzer.code_analyzer`)

- **Input:** path to, or text of, a Python source file.
- **Output:** a structured description of each function and method: name,
  qualified name, parameters (with defaults and annotations), return
  annotation, docstring, and structural hints such as branches, raised
  exceptions, and loops.
- **Constraint:** purely static. It uses `ast.parse` and never imports or
  executes the target code.

### 2. LLM Test Generator (`test_agent.agent.test_generator`)

- **Input:** analyzer output, plus optional feedback from a prior iteration.
- **Output:** pytest test source code, which is untrusted.
- Builds prompts from versioned templates and calls the LLM through a small
  provider interface. That makes the provider configurable and lets tests use a
  deterministic fake.
- Serves both Baseline B (one call) and the Experimental approach (repeated
  calls driven by the feedback loop).

### 3. Test Validator

- A cheap, static check before execution: does the generated code parse, does it
  import only the module under test, `pytest`, and allowed standard-library
  modules, and does it contain at least one test function?
- Rejects obviously invalid output early and produces a diagnosis the feedback
  loop can use. It can live in `agent` or `execution`; this will be decided
  during implementation.
- This is a quality filter, **not** a security boundary. Isolation is provided
  by the runner.

### 4. Isolated Test Runner (`test_agent.execution.test_runner`)

- **Input:** generated test source plus the target implementation (correct or
  buggy).
- **Output:** a structured run result: per-test outcome (pass, fail, error,
  timeout), tracebacks, captured output (truncated), and coverage data.
- **Security model.** Generated tests are untrusted executable code. The
  runner must support:
  - container isolation (for example, a disposable Docker container per run);
  - restricted filesystem access: a temporary workspace containing only the
    target module and the tests;
  - disabled networking;
  - resource limits on CPU, memory, process count, and output size;
  - a wall-clock timeout (`Settings.execution_timeout_seconds`);
  - no access to host credentials: a clean environment with no inherited
    variables, API keys, home directory, or SSH/cloud configuration.
- Runs no code on the host Python process.

### 5. Feedback Loop (`test_agent.agent.feedback_loop`)

- **Input:** run results from the runner.
- Classifies each failure as either:
  - an **invalid test** (syntax or import error, wrong API usage, a wrong
    expected value on the *correct* implementation), which should be revised;
    or
  - a **potential implementation bug**, which should be kept.
- Sends targeted feedback to the generator and repeats up to
  `Settings.max_revision_attempts` times, or stops early when the suite is
  stable.
- Records each iteration (prompt, response, run result) for reproducibility.

### 6. Metrics Collector (`test_agent.evaluation.metrics`)

- **Input:** final test suites and run records for every approach.
- Computes test validity, statement and branch coverage, and bug detection rate,
  then aggregates the results into pandas tables in `results/`.
- Treats all three approaches identically.

## Supporting the three evaluation approaches

| Approach     | How the test suite is produced                      | Shared stages        |
| ------------ | --------------------------------------------------- | -------------------- |
| Baseline A   | Loaded from `benchmarks/manual_tests/`              | Runner, Metrics      |
| Baseline B   | Analyzer → Generator, run once (no feedback)        | Validator, Runner, Metrics |
| Experimental | Analyzer → Generator ⇄ Runner via Feedback Loop     | Validator, Runner, Metrics |

Only the way tests are produced differs. Execution and measurement code is
shared so the comparison is fair.

**Note on feedback and the buggy variants.** During the iterative loop, tests
receive execution feedback from the **correct** implementation only. Buggy
variants are used only for final measurement, so their behaviour never leaks
into test generation.

## Configuration

`test_agent.config.settings.load_settings()` returns an immutable `Settings`
object built from `TEST_AGENT_*` environment variables (optionally from `.env`)
with safe defaults. Components receive settings as arguments rather than
reading the environment themselves.

## Data flow and artifacts

- Intermediate objects are dataclasses that can be serialized to JSON.
- Each experiment run writes raw records (per function, per approach, per
  iteration) and aggregated metrics to `results/`, along with the settings and
  model details used.

## As built

| Component | Module | Notes |
| --- | --- | --- |
| AST Analyzer | `analyzer/code_analyzer.py` | `analyze_source` → `ModuleInfo` / `FunctionInfo`; `describe` summarizes it for the prompt. Module-level string literals (QuixBugs keeps old code in them) are hidden from the prompt; line numbers are kept so feedback can cite them. |
| LLM interface | `agent/llm.py`, `agent/copilot.py` | `LLMClient` protocol. Default `ClaudeCLIClient` runs `claude -p` with no tools, no settings files, no MCP servers, no session persistence, in an empty temp directory, and retries on failure. Opt-in `CopilotSDKClient` uses the official optional SDK in empty mode, separate temporary storage, a replacement system prompt, no discovery, no tools, and deny-all permissions. It verifies the initialized tool list before sending prompts and uses supported token or `gh` authentication. No application-level Copilot retries; public SDK usage metrics are recorded, with unavailable USD cost kept null. `FakeLLMClient` is used in tests. Sampling uses model defaults; no temperature or seed is configured. |
| Prompts | `agent/prompts.py` | `PROMPT_VERSION` is recorded with every result. A revision prompt is the generation prompt plus the previous tests and the feedback. |
| Generator | `agent/test_generator.py` | Extracts the longest fenced code block. |
| Test Validator | `agent/validator.py` | Lives in `agent`. Statically invalid files are not run; their errors go back as feedback. |
| Runner | `execution/test_runner.py` + `docker/sandbox/` | One disposable container per run. The in-container driver runs pytest in a child process with a plugin that streams one JSON line per test phase, so results survive crashes. Outcomes: passed, failed, error, timeout, skipped, crashed. |
| Shared suite runs | `execution/suite_run.py` | `run_on_correct` (all the feedback loop sees) and `run_full` (adds the buggy version, used only for measurement). |
| Feedback Loop | `agent/feedback_loop.py` | Attempt 0 is the one-shot suite. Stops when all tests pass with 100% line and branch coverage, or after `max_revision_attempts` revisions. The final suite is the last attempt. |
| Mutation analysis | `mutation.py`, `execution/suite_run.run_mutants` | Six AST operators (AOR, ROR, LCR, UOD, CRP, SDL) inside function bodies, deduplicated, capped at `max_mutants` per program with a fixed seed. Mutant runs stop at the first failing test. Only measurement uses them. |
| Metrics | `evaluation/metrics.py` | `compute_metrics` (per suite) and `summarize` (pandas). |
| Orchestration | `experiment.py`, `scripts/run_experiment.py` | Every attempt of every LLM run is evaluated after the loop ends, giving per-iteration curves. Results are appended to `records.jsonl`; reruns resume. |

Security notes: the sandbox runs with `--network none`, `--read-only`, a 64 MB
tmpfs, memory/CPU/PID/open-file/file-size limits, `--cap-drop ALL`,
`no-new-privileges`, and user 65534, with only the workspace mounted
read-only and no environment variables passed. The JSON the container
prints is trusted as a report; a deliberately malicious test could forge it,
which is acceptable for LLM-written (not adversarial) tests and is listed as a
limitation.

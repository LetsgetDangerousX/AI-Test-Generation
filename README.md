# AI Test Generation Agent

**[Read the paper (PDF)](paper/AI-Test-Generation-Paper.pdf)**

*When Execution Feedback Matters: Iterative Unit Test Generation with Claude Sonnet and Haiku on QuixBugs*
by Amber Ferrell, Samuel Brossard, and David Hart, Colorado State University

> **Status: complete.** The agent, sandbox, benchmark suite, and experiment
> harness are implemented and tested, and the experiment has been run on two
> models. The official results are `results/sonnet-v2/`, `results/haiku-v2/`,
> and `results/comparison/` (see [Results](#results)).

## Project overview

An AI agent that analyzes Python source code and automatically generates
pytest unit tests. Unlike one-shot generation, the agent runs its generated
tests in an isolated Docker sandbox, reads the results (failures, uncovered
lines and branches), and revises the tests over several rounds.

## Research question

> Does iterative AI-driven test generation improve test validity, code coverage,
> and bug detection compared with one-shot LLM test generation and traditional
> baseline testing?

| Approach         | Description                                            |
| ---------------- | ------------------------------------------------------ |
| **Baseline A**   | Manually written tests (the QuixBugs test suite)       |
| **Baseline B**   | One-shot LLM-generated tests (attempt 0 of each run)   |
| **Experimental** | Iterative LLM-generated tests with execution feedback  |

## Features

1. Static AST analysis of the code under test (signatures, branches, loops,
   raised exceptions, recursion, generators). It never imports the code.
2. Test generation with Claude through the Claude Code CLI, behind a small
   provider interface (a deterministic fake is used in unit tests).
3. Static validation of the generated test file (parses, has tests, imports
   only what exists in the sandbox).
4. Sandboxed execution in Docker: no network, read-only filesystem, CPU,
   memory, process and file-size limits, per-test and whole-run timeouts, no
   host environment or credentials.
5. A feedback loop that sends failures and uncovered lines/branches from the
   **correct** implementation back to the LLM, up to N revisions.
6. Evaluation on the 40 QuixBugs programs (correct and buggy versions).
7. Metrics: test validity, line and branch coverage, bug detection, mutation
   score, plus LLM calls, tokens, and cost; tables and figures for the report.

## Architecture overview

```
Source Code → AST Analyzer → LLM Test Generator → Test Validator
            → Docker Sandbox Runner → Feedback Loop → Metrics
                                          │
                                          └──► (revise tests, up to N times)
```

| Module                                 | Responsibility                                     |
| -------------------------------------- | -------------------------------------------------- |
| `test_agent.analyzer.code_analyzer`    | Static AST analysis                                |
| `test_agent.agent.llm`                 | LLM interface: Claude CLI, optional Copilot SDK, fake |
| `test_agent.agent.prompts`             | Versioned prompt templates                         |
| `test_agent.agent.test_generator`      | LLM call and code extraction                       |
| `test_agent.agent.validator`           | Static checks on generated tests                   |
| `test_agent.agent.feedback_loop`       | Generate → run → revise loop                       |
| `test_agent.execution.test_runner`     | Docker sandbox runner                              |
| `test_agent.execution.suite_run`       | Same runs for every approach (correct, then buggy) |
| `test_agent.evaluation.metrics`        | Validity, coverage, detection, summaries           |
| `test_agent.benchmarks`                | Loads the QuixBugs benchmark suite                 |
| `test_agent.mutation`                  | Generates mutants for mutation analysis            |
| `test_agent.experiment`                | Runs and records each approach                     |
| `docker/sandbox/`                      | Sandbox image, in-container driver and plugin      |

See [docs/architecture.md](docs/architecture.md).

## Repository structure

```
.
├── src/test_agent/         # Application package (src layout)
├── docker/sandbox/         # Sandbox image for untrusted tests
├── benchmarks/
│   ├── correct/            # QuixBugs correct programs (verbatim)
│   ├── buggy/              # QuixBugs buggy programs (verbatim)
│   ├── manual_tests/       # Baseline A: QuixBugs tests (imports adapted)
│   ├── support/node.py     # Node class used by the graph programs
│   └── manifest.json       # Programs, specs, QuixBugs commit
├── scripts/
│   ├── import_quixbugs.py  # Rebuilds benchmarks/ from a QuixBugs checkout
│   ├── run_experiment.py   # Runs the experiment
│   └── analyze_results.py  # Tables and figures (one run or a comparison)
├── tests/                  # Tests for this project's own code
├── results/
│   ├── sonnet-v2/          # Official run: Claude Sonnet 5.5
│   ├── haiku-v2/           # Official run: Claude Haiku 5.5
│   ├── comparison/         # Official Sonnet vs Haiku comparison
│   └── sonnet/, haiku/     # Earlier runs, superseded (see Results)
└── docs/                   # Architecture, experiment design, dev guide
```

## Prerequisites

- Python **3.11 or newer**
- **Docker** (Docker Desktop on macOS/Windows), running
- The **Claude Code CLI** (`claude`), logged in with a Claude account. Only
  needed to generate tests; the unit tests do not need it.

## Installation

```bash
git clone https://github.com/sambrossard/CS440-FInal-Project.git
cd CS440-FInal-Project
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
docker build -t cs440-test-agent-sandbox:1 docker/sandbox
```

On **Windows**, set `PYTHONUTF8=1` (for example `$env:PYTHONUTF8 = "1"` in
PowerShell) before running the agent or the experiment. Without it, Python
uses the cp1252 code page for text, and prompts containing non-ASCII
characters can fail with `UnicodeEncodeError: 'charmap'`.

Optional: `cp .env.example .env` to change the model, limits, or repetitions.
To run the experiment on a separate Claude account, log it in once with
`CLAUDE_CONFIG_DIR=~/.claude-cs440 claude` (then `/login`) and set
`TEST_AGENT_CLAUDE_CONFIG_DIR=~/.claude-cs440` in `.env`.
**Never commit `.env`.**

### Optional local GitHub Copilot provider

The team experiment default remains `claude-cli`, with no SDK dependency.
For local demos, install the optional official Copilot SDK provider. It uses
supported Copilot authentication, not a separate model API key:

```powershell
python -m pip install -e ".[copilot]"
python -m copilot download-runtime --in-process
gh auth login  # only if GitHub CLI is not already authenticated
```

In your ignored `.env`, select the provider and a model available to your
Copilot account:

```dotenv
TEST_AGENT_LLM_PROVIDER=copilot-sdk
TEST_AGENT_LLM_MODEL=gpt-6.1-sol
TEST_AGENT_RESULTS_DIR=experiments/copilot-local
```

Use the SDK-managed matching runtime, not a VS Code `copilot` shim. If
Microsoft Store Python virtualizes the cache and startup cannot locate
`runtime.node`, set `TEST_AGENT_COPILOT_RUNTIME_PATH` to the physical cached
`copilot-runtime.exe` beside that library. The download command prints the
library location; keep machine-specific paths in the ignored `.env`.

The provider spawns an independent runtime in SDK **empty mode**, with fresh
temporary storage, discovery disabled, an explicitly empty tool allowlist,
and a deny-all permission handler. It initializes and verifies the actual
tool list is empty **before sending a prompt**; unverified isolation fails
closed. Empty mode disables custom instructions, plugins, skills, hooks,
and cross-session memory. The supplied system prompt replaces the default.
The runtime does not inherit enclosing-agent session variables or BYOK
routing. Authentication uses supported token environment variables or the
existing `gh` login fallback; it does not extract credentials from VS Code.

Keep these runs separate from the team's Claude experiment. Copilot reports
tokens, premium requests, and native `nano_aiu` usage, not a USD price:
`cost_usd` and cumulative USD cost are recorded as unknown (`null`), not free.
The application does not retry failed Copilot completions. Usage comes from
the SDK's public session metrics API.
See [Copilot CLI authentication](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/authenticate-copilot-cli)
for supported sign-in methods.

Offline SDK-provider tests use fakes and need the optional extra installed;
without it, only those SDK-specific tests are skipped.

## Running tests

```bash
python -m pytest            # no API key or network needed
python -m pytest --cov
```

The Docker end-to-end test (`-m docker`) runs when Docker and the sandbox
image are available and is skipped otherwise.

## Running linting

```bash
ruff check .
ruff format --check .
```

## Running the agent on one file (demo)

```bash
test-agent generate path/to/module.py --out test_module.py
```

It prints each attempt (tests passing, line and branch coverage) and writes
the final test file.

## Running the experiment

```bash
# Pilot on two programs, one repetition
python scripts/run_experiment.py --run-id pilot --benchmarks gcd lis --reps 1

# Full experiment: 40 programs, manual + LLM, repetitions from settings (3)
python scripts/run_experiment.py --run-id main

# Tables and figures
python scripts/analyze_results.py results/main
```

Compare completed model runs with the same benchmarks, approaches, and repetitions:

```bash
python scripts/analyze_results.py results/sonnet-v2 results/haiku-v2 --out results/comparison
```

This writes `comparison.csv`, `comparison.md`, and `fig_comparison.png`, grouped
by run, recorded model, and approach. Relative mutation scores use the union
of mutants killed across **all** supplied runs, per benchmark. The script
requires matching `benchmarks_sha` values in every run's `fingerprint.json`
(covering correct code, buggy code, and manual tests), and rejects mismatched
suite sets or mutant IDs/sources rather than comparing different experimental
subjects. Multi-run comparisons reject older runs without benchmark fingerprints;
analyze those runs individually or collect new fingerprinted runs. Do not
reconstruct fingerprints from today's sources for historical results.
Infrastructure-unmeasured mutants are excluded using the existing metric rules;
the table counts suites with an
unmeasured relative score. Older records without measured IDs are usable only
when their measured count matches the complete saved mutant manifest.
Use `--no-figures` for tables only. Single-run analysis is unchanged.

Re-running the same `--run-id` resumes and skips finished jobs. Each run
records its settings, model, prompt version, sandbox image ID, QuixBugs commit,
and repository commit in `results/<run-id>/config-*.json`, and keeps every
prompt, response, generated test file, and sandbox result in `raw/`.

## Results

The report's numbers come from these folders:

| Folder | What it contains |
| --- | --- |
| `results/sonnet-v2/` | Claude Sonnet 5.5 (`claude-sonnet-5-5`): 40 programs, manual baseline plus 3 LLM repetitions (160 jobs) |
| `results/haiku-v2/` | Claude Haiku 5.5 (`claude-haiku-5-5`): same design (160 jobs) |
| `results/comparison/` | Both models side by side: `comparison.md`, `comparison.csv`, `fig_comparison.png` |

Each run folder holds `records.jsonl` (one row per evaluated suite),
`analysis/` (summary tables, the paired one-shot vs. iterative sign test, the
per-attempt curve, LLM cost, figures), `raw/` (every prompt, response,
generated test file, and sandbox result), `config-*.json`, and
`fingerprint.json`.

Both official runs were made on one machine, from commit `83f41ae`, with the
same sandbox image (`sha256:02fc58175248…`), Python 3.12.1, prompt version
`v1`, and default settings (3 repetitions, up to 3 revisions, 30 mutants per
program, 3 s per-test timeout). To reproduce them:

```bash
TEST_AGENT_LLM_MODEL=claude-sonnet-5-5 python scripts/run_experiment.py --run-id sonnet-v2
TEST_AGENT_LLM_MODEL=claude-haiku-5-5  python scripts/run_experiment.py --run-id haiku-v2
python scripts/analyze_results.py results/sonnet-v2
python scripts/analyze_results.py results/haiku-v2
python scripts/analyze_results.py results/sonnet-v2 results/haiku-v2 --out results/comparison
```

LLM output is not deterministic, so a new run gives similar but not
identical numbers. The raw outputs make every metric recomputable without
new LLM calls.

`results/sonnet/` and `results/haiku/` are earlier runs, kept for
transparency and **not used in the report**. They were made on different
machines, sandbox images, and code revisions (the Sonnet run predates the
fingerprint and the resume-safety fixes), so they are not comparable with
each other.

### Known limitations of the official runs

- **Record cap (Haiku only).** The sandbox driver keeps at most 3,000 result
  records (999 tests). Suites with more tests had every test after the 999th
  marked `crashed`. This affected 4 Haiku one-shot suites (`to_base` rep 2,
  `bitcount` rep 1, `get_factors` reps 0 and 2) and one intermediate attempt.
  Haiku's one-shot validity (0.937) is therefore a lower bound; if all
  truncated tests had passed it would be about 0.946. In those 4 runs the
  feedback loop also saw these false crashes. Final iterative suites and all
  Sonnet suites stayed under the cap and are unaffected.
- **Retried jobs.** `results/haiku-v2/errors.jsonl` lists two jobs
  (`levenshtein` rep 2, `lcs_length` rep 1) that failed with a Windows
  encoding error (`UnicodeEncodeError: 'charmap'`). They were re-run and
  completed; all 160 jobs have results.
- **"-dirty" commit flag.** Every run's config records the commit with
  `-dirty`. The script counts the run's own new, untracked `results/<run-id>/`
  folder as a change; the code itself was at the recorded commit.
- **Timing-sensitive manual case.** One slow QuixBugs `levenshtein` case
  passes or hits the 3 s per-test limit depending on the machine. This is why
  the manual validity is 0.990 in the official runs and 0.994 in the earlier
  Sonnet run.
- Broader threats to validity (data contamination, the manual-test ceiling,
  equivalent mutants, no temperature control in the CLI) are discussed in
  [docs/experiment_design.md](docs/experiment_design.md).

## Evaluation method

Each approach's suite runs in the same sandbox against the correct program,
then (valid tests only) against the buggy program:

- **Test validity:** fraction of collected tests that pass on the correct
  program.
- **Coverage:** line and branch coverage of the correct program by the valid
  tests.
- **Bug detection:** the bug is detected if at least one valid test fails on
  the buggy program.
- **Mutation score:** the share of mutants (up to 30 small, deterministic
  faults per program: operator swaps, constant changes, statement deletion)
  killed by at least one valid test. Also reported relative to the mutants
  that any suite kills. Run for the manual, one-shot, and final iterative
  suites.

See [docs/experiment_design.md](docs/experiment_design.md).

## Documentation

- [TASKS.md](TASKS.md): team task list and code map
- [docs/architecture.md](docs/architecture.md): component design and data flow
- [docs/experiment_design.md](docs/experiment_design.md): methodology
- [docs/development_guide.md](docs/development_guide.md): workflow and checklist
- [AGENTS.md](AGENTS.md): instructions for AI coding assistants

## Benchmark credit

The benchmark programs and manual tests come from QuixBugs (Lin, Koppel, Chen,
and Solar-Lezama, 2017), https://github.com/jkoppel/QuixBugs, MIT license.

## Course deliverables

Runnable source code, this README, `requirements.txt`, the GitHub repository
link, a ZIP archive of the project (`group_name.zip`), a research report (at
least four pages, in the venue's format), peer evaluations, and a presentation
or video demo.

> **Academic integrity:** AI assistance is permitted for implementation but
> **not** for writing the final research report. The report is written by the
> group members.

## GitHub repository

https://github.com/sambrossard/CS440-FInal-Project

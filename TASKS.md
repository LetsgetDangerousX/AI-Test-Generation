# Team tasks: what's left and who does what

**Deadline: Wednesday, November 25.** Start with your own section below.
When you finish a task, tick it here in your PR.

Read first: [README.md](README.md) (setup and commands) and
[AGENTS.md](AGENTS.md) (rules for the code, which every AI assistant must
follow too).

## Where the project stands

- **Done:**
  - the agent: AST analyzer, Claude client, prompts, validator, feedback loop
  - the Docker sandbox
  - the 40 QuixBugs benchmarks and the manual baseline
  - metrics, including the mutation score
  - the experiment runner and analysis script
  - the `test-agent generate` demo CLI
  - 71 passing tests
  - all of this is in PR #1
- **Done (Nov 22):** the Sonnet experiment run, committed in `results/sonnet/`
  (160 jobs, 0 failures; tables and figures in `results/sonnet/analysis/`).
- **Not started:** the Haiku run, the cross-model comparison on real results,
  bug-type labels, the failure analysis, the report, the video, and the submission.
  Cross-model comparison tooling is implemented and tested with synthetic records.

## Rules that apply to everyone

- **The report is written by us, without AI.** Only grammar and typo tools are
  allowed. AI is allowed for code.
- **Never invent numbers.** Every number in the report must come from
  `results/`, from the tables and figures `scripts/analyze_results.py` writes.
- **Don't edit `benchmarks/correct/` or `benchmarks/buggy/`.** Adding labels to
  `benchmarks/manifest.json` is fine.
- **Never commit `.env` or any token.**
- Work on a branch and open a PR to `main`. Run `python -m pytest`,
  `ruff check .` and `ruff format --check .` before pushing code.
- **The instructor may question any of us about the implementation.** Skim the
  code map at the end of this file so you can explain each piece.

---

## Sam

- [x] **Finish the Sonnet run.** It's running. If it stops (usage limit, crash), rerun
      the same command; it resumes:
      `python scripts/run_experiment.py --run-id sonnet`
- [x] Run `python scripts/analyze_results.py results/sonnet`, check
      `results/sonnet/errors.jsonl` is empty, and commit `results/sonnet/`.
- [ ] Merge PR #1 once someone has looked at it.
- [ ] **Failure analysis (Sonnet):** read 10–15 runs in `results/sonnet/raw/<program>/rep*/`.
      Compare `attempt0_tests.py` with the last attempt. For each run, note
      what the one-shot tests got wrong (wrong expected values? missed edge
      cases?) and what the revisions fixed. Gives the Discussion concrete
      examples. Pick runs where `n_attempts > 1` in `records.jsonl`.
- [ ] Report: Introduction and Discussion (see the report plan below).
- [ ] Submission: build `group_name.zip` (code, README, `requirements.txt`, results),
      check the README has the GitHub link, collect peer evaluations.

## Amber

- [ ] **Haiku run** on your own Claude account. Pull the latest branch first: it
      includes the resume-safety fixes from David's review. One-time setup:
      ```bash
      git pull && git switch experiment-pipeline   # or main after PR #1 merges
      python -m venv .venv && source .venv/bin/activate
      python -m pip install -r requirements.txt && python -m pip install -e .
      docker build -t cs440-test-agent-sandbox:1 docker/sandbox
      python -m pytest                      # should be all green
      claude                                # log in once, then exit
      ```
      Then:
      ```bash
      TEST_AGENT_LLM_MODEL=claude-haiku-5-5 python scripts/run_experiment.py --run-id haiku
      python scripts/analyze_results.py results/haiku
      ```
      If you hit a usage limit, wait and rerun the same command (it resumes).
      Commit `results/haiku/` in a PR. Do not change any other setting, so the
      two runs stay comparable.
- [ ] **Bug-type labels:** add `"bug_type": "<class>"` to each program in
      `benchmarks/manifest.json`. To find the bug, diff the two versions, e.g.
      `diff benchmarks/correct/gcd.py benchmarks/buggy/gcd.py`. Use the defect
      classes from the QuixBugs paper (Lin et al., 2017, Table 1 or the
      program list). Check the exact names against the paper:
      incorrect assignment operator, incorrect variable, incorrect comparison
      operator, missing condition, missing/added +1, variable swap, incorrect
      array slice, variable prepend, incorrect data structure constant,
      incorrect method called, incorrect field dereference, missing arithmetic
      expression, missing function call, missing line.
      This lets us report which kinds of bugs each approach misses.
- [ ] **Failure analysis (Haiku):** same as Sam's task, on `results/haiku/raw/`.
- [ ] Report: Results and Conclusion and Future Work.

## David

- [x] **Cross-model comparison tooling:** extend `scripts/analyze_results.py` (or add
      `scripts/compare_runs.py`) to take several run folders, e.g.
      `results/sonnet results/haiku`, and write one table and one figure that
      compare the models across approaches and metrics. Reuse `load()` and
      `summarize()` from the existing script. Note: compute the relative mutation
      score over the union of mutants killed in **both** runs, so the two
      models are compared against the same pool. Add a test for any pure
      function you write. You can test it on a pilot folder before the
      real runs are in.
      Implemented in `scripts/analyze_results.py`; run
      `python scripts/analyze_results.py results/sonnet results/haiku --out results/comparison`
      after Haiku is available. Writes `comparison.csv`, `comparison.md`, and
      `fig_comparison.png`. Requires matching benchmark/approach/repetition suites,
      matching saved benchmark fingerprints, and identical mutant IDs/sources.
      Offline tests cover the comparison, legacy/unmeasured mutants, rejected
      subject mismatches or missing fingerprints, output files, and single-run
      compatibility. Legacy runs without fingerprints support single-run analysis
      only. The real cross-model analysis is still pending the Haiku run.
- [x] Add `.github/copilot-instructions.md` with one line pointing to `AGENTS.md`.
- [ ] Report setup: choose the venue (see below), get its LaTeX/Word template,
      and create the report skeleton with the required sections.
- [ ] Report: Related Work and Method.
- [ ] **Demo recording:** a short screen recording of
      `test-agent generate benchmarks/correct/gcd.py --out /tmp/test_gcd.py`
      (needs a Claude login; use Sam's machine if needed) for the video.

## Everyone

- [ ] Report written together (4+ pages, venue format). Each section is
      drafted by one person and read by the others.
- [ ] Video, at most 3 minutes (or the presentation if in person). Everyone
      presents a part and shows their face. **The video must walk through the
      code functions** and say how they answer the research question; use the
      code map below.
- [ ] Peer evaluation: each of us rates the others 0–100 (the total must be 300). Send it
      in a private Teams message to the instructor, cc the TAs, file renamed with
      your first name and the assignment name.
- [ ] Optional extra credit: submit to a track, plus a replication package
      (anonymized GitHub or the ZIP) on Zenodo or FigShare.

---

## Report plan

The required sections are Abstract, Introduction, Related Work, Method, Results,
Discussion, Conclusion and Future Work.

| Section | Draft | Where the material is |
|---|---|---|
| Abstract | all, last | — |
| Introduction | Sam | the research question, in README and `docs/experiment_design.md` |
| Related Work | David | LLM test generation, QuixBugs, mutation testing, feedback / self-repair loops |
| Method | David | `docs/architecture.md`, `docs/experiment_design.md` |
| Results | Amber | `results/*/analysis/` (summary, paired, by_attempt, cost, figures) |
| Discussion | Sam | the failure analyses, the threats to validity in `docs/experiment_design.md` |
| Conclusion and Future Work | Amber | — |

Venue: aim for a short paper at an ICSE 2027 co-located workshop on
software testing, as a tool or early-results paper. Use that venue's template.
Confirm the choice with the group.

Points the report must state honestly (from `docs/experiment_design.md`):
- QuixBugs' manual tests were written to expose these exact bugs, so they are a
  ceiling, not a neutral baseline.
- QuixBugs is public, so the models may have seen it during training.
- One-shot is attempt 0 of each iterative run, so the comparison is paired.
- The iterative approach makes more LLM calls; report its cost (`cost.csv`).
- The CLI exposes no temperature or seed; three repetitions estimate the variance.

## Timeline

| When | What |
|---|---|
| Mon Nov 23 | Sonnet and Haiku runs committed; bug labels; comparison script; report skeleton |
| Mon night to Tue | failure analyses; report drafts; video script |
| Tue Nov 24 | report review; record the video; build the ZIP |
| Wed Nov 25 | submit |

## Code map (for the video and Q&A)

| Step | Function | File |
|---|---|---|
| Analyze code | `analyze_source`, `describe` | `src/test_agent/analyzer/code_analyzer.py` |
| Build prompts | `generation_prompt`, `revision_prompt` | `src/test_agent/agent/prompts.py` |
| Call the LLM | `ClaudeCLIClient.complete` | `src/test_agent/agent/llm.py` |
| Check generated tests | `validate_test_source` | `src/test_agent/agent/validator.py` |
| Run in the sandbox | `SandboxRunner.run`, `docker_command` | `src/test_agent/execution/test_runner.py` |
| Feedback loop | `run_feedback_loop`, `format_feedback` | `src/test_agent/agent/feedback_loop.py` |
| Same evaluation for all | `run_on_correct`, `run_full`, `run_mutants` | `src/test_agent/execution/suite_run.py` |
| Mutants | `generate_mutants` | `src/test_agent/mutation.py` |
| Metrics | `compute_metrics`, `summarize` | `src/test_agent/evaluation/metrics.py` |
| Experiment | `run_manual`, `run_llm` | `src/test_agent/experiment.py` |
| Results | `scripts/analyze_results.py` | — |

# Development Guide

## Branch naming

Use `<type>/<short-description>` in kebab-case. Never commit directly to `main`.

| Prefix      | Use for                         | Examples                        |
| ----------- | ------------------------------- | ------------------------------- |
| `feature/`  | New functionality               | `feature/code-analyzer`, `feature/llm-generator`, `feature/test-execution`, `feature/evaluation` |
| `fix/`      | Bug fixes                       | `fix/settings-int-parsing`      |
| `docs/`     | Documentation only              | `docs/experiment-design`        |
| `bench/`    | Benchmark subjects and manual tests | `bench/string-utils`        |
| `exp/`      | Experiment configs and runs     | `exp/pilot-run`                 |

## Pull request workflow

1. **Create a feature branch** from an up-to-date `main`:
   `git switch main && git pull && git switch -c feature/code-analyzer`
2. **Implement one focused change.** Keep PRs small, ideally a few hundred
   lines or fewer.
3. **Add tests** for any new behaviour.
4. **Run local validation** (see below).
5. **Open a pull request** against `main` with a short description of what
   changed, why, and how it was tested.
6. **Request review** from at least one other group member.
7. **Merge after approval** and passing validation. Prefer squash merges, then
   delete the branch.

## Testing expectations

- New functionality ships with tests in `tests/`.
- Tests must run offline with no API key. Fake the LLM provider.
- Tests must be deterministic. Fix seeds and avoid depending on wall-clock time.
- Do not add tests that pass trivially or that imply unfinished features work.
- Keep tests for the project's own code (`tests/`) separate from benchmark
  manual tests (`benchmarks/manual_tests/`).

## Code review expectations

Reviewers check that:

- The change is focused and matches the architecture boundaries in
  [AGENTS.md](../AGENTS.md).
- Tests exist, are meaningful, and pass.
- No generated code is executed outside the isolated runner.
- No secrets, API keys, or `.env` files are committed.
- New dependencies are justified and added to both `pyproject.toml` and
  `requirements.txt`.
- Benchmark files are not modified unless the PR is about benchmarks.
- No results or metrics are fabricated or hand-edited.

## Local development commands

```bash
# Setup (once)
python3 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .

# Everyday
python -m pytest                       # run tests
python -m pytest --cov                 # tests + coverage report
python -m pytest tests/test_settings.py -v   # one file
ruff check .                           # lint
ruff check --fix .                     # lint + autofix
ruff format .                          # format
ruff format --check .                  # verify formatting
```

## Submission verification checklist

Before creating the final ZIP and submitting:

- [ ] A fresh clone installs cleanly into a new virtual environment with
      `pip install -r requirements.txt` and `pip install -e .`.
- [ ] `python -m pytest` passes.
- [ ] `ruff check .` and `ruff format --check .` pass.
- [ ] The README setup and run instructions work exactly as written.
- [ ] `requirements.txt` lists every runtime and development dependency.
- [ ] The README contains the correct GitHub repository link.
- [ ] No secrets in the repo: `.env` absent, `.env.example` has blank values,
      and `git log` contains no keys.
- [ ] Results in `results/` came from real runs, with their settings recorded.
- [ ] The ZIP excludes `.venv/`, caches, and `.env`. For example:
      `git archive --format=zip -o group7-final.zip HEAD`.
- [ ] The research report (at least four pages; Abstract, Introduction, Related
      Work, Method, Results, Discussion, Conclusion, Future Work) was written by
      the group, without AI assistance.
- [ ] Peer evaluations submitted.
- [ ] Presentation or video demonstration prepared.

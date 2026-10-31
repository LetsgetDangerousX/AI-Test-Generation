# CLAUDE.md

Read **[AGENTS.md](AGENTS.md)** first. It holds the shared rules for this
repository (architecture boundaries, testing, security, reproducibility, and
academic integrity). This file only adds quick references.

## Quick commands

```bash
python -m pip install -r requirements.txt && python -m pip install -e .
python -m pytest            # tests (no API key needed)
python -m pytest --cov      # tests with coverage
ruff check .                # lint
ruff format --check .       # formatting check
```

## Key reminders

- Package lives in `src/test_agent/`. Tests live in `tests/`.
- Generated tests are untrusted. Never execute them on the host.
- Keep changes small and add tests for new behaviour.
- Never fabricate results, and never write the final research report.
- Do not commit, push, or create branches/PRs unless explicitly asked.

## More context

- [docs/architecture.md](docs/architecture.md)
- [docs/experiment_design.md](docs/experiment_design.md)
- [docs/development_guide.md](docs/development_guide.md)

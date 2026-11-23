"""Run-state safety for resumable experiments.

* ``load_records`` keeps only rows of complete jobs, so resume re-runs any
  job that was interrupted while its rows were being written.
* ``run_fingerprint`` / ``check_fingerprint`` refuse to resume a run whose
  results-affecting configuration changed (model, settings, prompts, sandbox
  image, benchmarks, mutants), so incomparable records are never mixed.
"""

import hashlib
import json
import os
from pathlib import Path

# Settings that do not change results (or legitimately change between
# resumes, like adding repetitions or switching to another logged-in account).
NON_RESULT_SETTINGS = {
    "workers",
    "mutation_workers",
    "results_dir",
    "claude_config_dir",
    "llm_timeout_seconds",
    "repetitions",
}


def job_key(row: dict) -> tuple[str, str, int]:
    return (row["benchmark"], row["approach"], row["rep"])


def load_records(path: Path) -> tuple[list[dict], bool]:
    """Rows of complete jobs, and whether anything had to be dropped.

    A job is complete when its ``is_final`` row is present (every job writes
    it last). Malformed lines (e.g. a write cut off by a crash) are dropped.
    """
    if not path.exists():
        return [], False
    rows, dropped = [], False
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            dropped = True
    complete = {job_key(r) for r in rows if r.get("is_final")}
    kept = [r for r in rows if job_key(r) in complete]
    return kept, dropped or len(kept) != len(rows)


def write_records(path: Path, rows: list[dict]) -> None:
    """Atomically replace the records file with ``rows``."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    os.replace(tmp, path)


def append_job(path: Path, rows: list[dict]) -> None:
    """Append one job's rows in a single write, flushed to disk."""
    with open(path, "a") as f:
        f.write("".join(json.dumps(r) + "\n" for r in rows))
        f.flush()
        os.fsync(f.fileno())


def _sha(data: object) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def run_fingerprint(
    settings_record: dict,
    *,
    prompt_version: str,
    prompts_source: str,
    sandbox_image_id: str,
    quixbugs_commit: str,
    benchmark_sources: dict[str, list[str]],
    mutant_sources: dict[str, list[str]],
) -> dict:
    """Everything that affects results, hashed where large."""
    settings = {
        k: v for k, v in settings_record.items() if k not in NON_RESULT_SETTINGS
    }
    return {
        "settings": settings,
        "prompt_version": prompt_version,
        "prompts_sha": _sha(prompts_source),
        "sandbox_image_id": sandbox_image_id,
        "quixbugs_commit": quixbugs_commit,
        "benchmarks_sha": _sha(benchmark_sources),
        "mutants_sha": _sha(mutant_sources),
    }


class IncompatibleRunError(RuntimeError):
    """The run directory holds results from a different configuration."""


def check_fingerprint(run_dir: Path, fingerprint: dict, has_records: bool) -> None:
    """Write the fingerprint for a new run, or verify it for a resumed one."""
    path = run_dir / "fingerprint.json"
    if not path.exists():
        if has_records:
            raise IncompatibleRunError(
                f"{run_dir} has results but no fingerprint.json (made by an older "
                "version). Use a new --run-id."
            )
        path.write_text(json.dumps(fingerprint, indent=2, sort_keys=True))
        return
    saved = json.loads(path.read_text())
    if saved != fingerprint:
        changed = sorted(
            k
            for k in set(saved) | set(fingerprint)
            if saved.get(k) != fingerprint.get(k)
        )
        if "settings" in changed:
            s, f = saved.get("settings", {}), fingerprint["settings"]
            changed += [
                f"settings.{k}" for k in sorted(set(s) | set(f)) if s.get(k) != f.get(k)
            ]
        raise IncompatibleRunError(
            f"{run_dir} was created with a different configuration "
            f"({', '.join(changed)}). Use a new --run-id."
        )

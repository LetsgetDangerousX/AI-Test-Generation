"""Run the experiment: manual, one-shot, and iterative suites on QuixBugs.

Usage:
    python scripts/run_experiment.py --run-id main
    python scripts/run_experiment.py --run-id pilot --benchmarks gcd sqrt --reps 1
    python scripts/run_experiment.py --run-id main --approaches manual

Writes to results/<run-id>/:
    config.json     settings, model, prompt version, image, commits
    records.jsonl   one row per evaluated suite (per LLM attempt)
    raw/            prompts, responses, generated tests, sandbox results
    errors.jsonl    jobs that failed (rerun the same command to retry them)

Re-running with the same --run-id skips (benchmark, rep) jobs already done.
"""

import argparse
import json
import platform
import random
import subprocess
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

from test_agent.agent import prompts
from test_agent.agent.llm import make_client
from test_agent.agent.prompts import PROMPT_VERSION, SYSTEM_PROMPT
from test_agent.benchmarks import load_benchmarks, source_commit
from test_agent.config.settings import load_settings
from test_agent.execution.test_runner import SandboxRunner
from test_agent.experiment import run_llm, run_manual, save_raw
from test_agent.mutation import generate_mutants
from test_agent.run_state import (
    IncompatibleRunError,
    append_job,
    check_fingerprint,
    job_key,
    load_records,
    run_fingerprint,
    write_records,
)

REPO = Path(__file__).resolve().parent.parent


def git_commit() -> str:
    proc = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True
    )
    dirty = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain"],
        capture_output=True,
        text=True,
    ).stdout.strip()
    return proc.stdout.strip() + ("-dirty" if dirty else "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    parser.add_argument(
        "--approaches", nargs="+", choices=["manual", "llm"], default=["manual", "llm"]
    )
    parser.add_argument("--benchmarks", nargs="+", default=None)
    parser.add_argument("--reps", type=int, default=None)
    parser.add_argument("--workers", type=int, default=None)
    args = parser.parse_args(argv)

    settings = load_settings()
    reps = args.reps or settings.repetitions
    workers = args.workers or settings.workers
    out = settings.results_dir / args.run_id
    raw = out / "raw"
    out.mkdir(parents=True, exist_ok=True)

    runner = SandboxRunner(settings)
    try:
        image = runner.image_id()
    except FileNotFoundError:
        print(
            "Docker executable not found. Install Docker Desktop, start it "
            "with Linux containers, and open a new terminal. Verify that "
            "'docker info' succeeds before running the experiment.",
            file=sys.stderr,
        )
        return 1
    if image is None:
        print(
            f"Sandbox image {settings.sandbox_image} not found. Build it with:\n"
            f"  docker build -t {settings.sandbox_image} docker/sandbox",
            file=sys.stderr,
        )
        return 1
    # Mutants and the fingerprint cover ALL benchmarks, so running a subset
    # first and the rest later is still one consistent run.
    all_benchmarks = load_benchmarks()
    benchmarks = load_benchmarks(names=args.benchmarks)
    # The same mutants for every approach: deterministic from source and seed.
    mutants = {
        b.name: generate_mutants(
            b.correct_source, settings.max_mutants, settings.random_seed
        )
        for b in all_benchmarks
    }

    records_path = out / "records.jsonl"
    records, dropped = load_records(records_path)
    fingerprint = run_fingerprint(
        settings.to_record(),
        prompt_version=PROMPT_VERSION,
        prompts_source=Path(prompts.__file__).read_text(),
        sandbox_image_id=image,
        quixbugs_commit=source_commit(),
        benchmark_sources={
            b.name: [b.correct_source, b.buggy_source, *b.manual_test_files.values()]
            for b in all_benchmarks
        },
        mutant_sources={n: [m.source for m in ms] for n, ms in mutants.items()},
    )
    try:
        check_fingerprint(out, fingerprint, has_records=records_path.exists())
    except IncompatibleRunError as exc:
        print(f"Refusing to resume: {exc}", file=sys.stderr)
        return 2
    if dropped:
        print("Dropping rows of interrupted jobs; they will be re-run.")
        write_records(records_path, records)
    for b in benchmarks:
        save_raw(raw / b.name / "mutants.json", [m.__dict__ for m in mutants[b.name]])

    config = {
        "started_at": datetime.now(UTC).isoformat(),
        "settings": settings.to_record(),
        "repetitions": reps,
        "prompt_version": PROMPT_VERSION,
        "system_prompt": SYSTEM_PROMPT,
        "sandbox_image_id": image,
        "quixbugs_commit": source_commit(),
        "repo_commit": git_commit(),
        "python": platform.python_version(),
        "benchmarks": [b.name for b in benchmarks],
        "approaches": args.approaches,
        "mutants_per_benchmark": {b.name: len(mutants[b.name]) for b in benchmarks},
    }
    (out / f"config-{datetime.now(UTC):%Y%m%dT%H%M%S}.json").write_text(
        json.dumps(config, indent=2)
    )

    done = {job_key(r) for r in records}
    jobs = []
    for b in benchmarks:
        if "manual" in args.approaches and (b.name, "manual", 0) not in done:
            jobs.append(("manual", b, 0))
        if "llm" in args.approaches:
            jobs += [
                ("llm", b, rep)
                for rep in range(reps)
                if (b.name, "llm", rep) not in done
            ]
    random.Random(settings.random_seed).shuffle(jobs)
    print(f"{len(jobs)} jobs to run ({len(done)} already done), {workers} workers.")

    llm = make_client(settings) if any(j[0] == "llm" for j in jobs) else None
    lock = threading.Lock()

    def job(kind, bench, rep):
        if kind == "manual":
            return run_manual(
                runner, bench, raw, mutants[bench.name], settings.mutation_workers
            )
        return run_llm(llm, runner, bench, rep, settings, raw, mutants[bench.name])

    failures = 0
    with ThreadPoolExecutor(workers) as pool:
        futures = {pool.submit(job, *j): j for j in jobs}
        for i, fut in enumerate(as_completed(futures), start=1):
            kind, bench, rep = futures[fut]
            try:
                rows = fut.result()
            except Exception as exc:  # keep going; record and retry later
                failures += 1
                with lock, open(out / "errors.jsonl", "a") as f:
                    f.write(
                        json.dumps(
                            {
                                "benchmark": bench.name,
                                "approach": kind,
                                "rep": rep,
                                "error": repr(exc),
                                "traceback": traceback.format_exc(),
                            }
                        )
                        + "\n"
                    )
                print(f"[{i}/{len(jobs)}] {kind} {bench.name} rep{rep}: ERROR {exc!r}")
                continue
            with lock:
                append_job(records_path, rows)
            final = rows[-1]
            line = final["line_coverage"]
            print(
                f"[{i}/{len(jobs)}] {kind} {bench.name} rep{rep}: "
                f"attempts={len(rows)} validity={final['validity']:.2f} "
                f"line={'n/a' if line is None else f'{line:.2f}'} "
                f"detected={final['detected']} "
                f"mutation={final.get('mutation_score')}"
            )
    print(f"Done. {failures} failed job(s). Results in {out}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

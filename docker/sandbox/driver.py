"""Entry point inside the sandbox container.

Reads /work/config.json (written by the host runner), copies the read-only
workspace to a writable tmpfs, runs pytest in a child process, and prints a
single JSON object to stdout:

    {"exit_code": int | None, "timed_out": bool, "records": [...],
     "coverage": {...} | None, "log_tail": str}

Pytest's own output goes to a file, so the tests cannot write to this
process's stdout. The host only parses what is printed here.
"""

import json
import os
import shutil
import subprocess
import sys

WORK = "/work"
WS = "/tmp/ws"
OUT = "/tmp/out"
MAX_RECORDS = 3000
LOG_TAIL = 3000


def coverage_summary(path, module):
    """Reduce coverage.py's JSON report to the module under test."""
    if not os.path.exists(path):
        return None
    with open(path) as f:
        report = json.load(f)
    data = report.get("files", {}).get(f"{module}.py")
    if data is None:
        return None
    summary = data["summary"]
    return {
        "num_statements": summary["num_statements"],
        "covered_lines": summary["covered_lines"],
        "num_branches": summary.get("num_branches", 0),
        "covered_branches": summary.get("covered_branches", 0),
        "missing_lines": data.get("missing_lines", []),
        "missing_branches": data.get("missing_branches", []),
    }


def main():
    with open(os.path.join(WORK, "config.json")) as f:
        cfg = json.load(f)
    shutil.copytree(WORK, WS)
    os.makedirs(OUT)
    results = os.path.join(OUT, "results.jsonl")
    cov_json = os.path.join(OUT, "coverage.json")

    env = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "PYTHONPATH": "/opt/sandbox",
        "PYTHONDONTWRITEBYTECODE": "1",
        "HOME": "/tmp",
        "SANDBOX_RESULTS": results,
        "COVERAGE_FILE": os.path.join(OUT, ".coverage"),
    }
    if cfg.get("select") is not None:
        select_path = os.path.join(OUT, "select.json")
        with open(select_path, "w") as f:
            json.dump(cfg["select"], f)
        env["SANDBOX_SELECT"] = select_path

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "--tb=short",
        "-p",
        "no:cacheprovider",
        "-p",
        "sandbox_plugin",
        f"--timeout={cfg['per_test_timeout']}",
        "--timeout-method=signal",
    ]
    if cfg.get("exitfirst"):
        cmd.append("-x")
    if cfg.get("coverage"):
        cmd += [
            f"--cov={cfg['module']}",
            "--cov-branch",
            f"--cov-report=json:{cov_json}",
        ]
    cmd += cfg["test_files"]

    exit_code, timed_out = None, False
    log_path = os.path.join(OUT, "pytest.log")
    with open(log_path, "w") as log:
        try:
            proc = subprocess.run(
                cmd,
                cwd=WS,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=cfg["overall_timeout"],
            )
            exit_code = proc.returncode
        except subprocess.TimeoutExpired:
            timed_out = True

    records = []
    if os.path.exists(results):
        with open(results) as f:
            for line in f:
                if len(records) >= MAX_RECORDS:
                    break
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    with open(log_path, errors="replace") as f:
        log_tail = f.read()[-LOG_TAIL:]

    coverage = None
    if cfg.get("coverage"):
        coverage = coverage_summary(cov_json, cfg["module"])
    print(
        json.dumps(
            {
                "exit_code": exit_code,
                "timed_out": timed_out,
                "records": records,
                "coverage": coverage,
                "log_tail": log_tail,
            }
        )
    )


if __name__ == "__main__":
    main()

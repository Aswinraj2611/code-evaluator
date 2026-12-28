"""Run Python submissions against test cases, score them and rank them.

Usage: python evaluator.py problems/two_sum.json submissions/two_sum --html report.html
"""
import argparse
import json
import math
import os
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from report import to_html, to_text

RUNNER = Path(__file__).with_name("runner.py").resolve()
IMAGE = "python:3.13-slim"
# Windows needs SYSTEMROOT to start Python. Nothing else is passed on, so a submission cannot read keys or tokens.
CLEAN_ENV = {name: os.environ[name] for name in ("SYSTEMROOT",) if name in os.environ}


def same(output, expected):
    """Compare two JSON values. Floats may differ slightly, and True is not the same as 1."""
    if isinstance(output, bool) or isinstance(expected, bool):
        return output is expected
    if isinstance(output, (int, float)) and isinstance(expected, (int, float)):
        if isinstance(output, int) and isinstance(expected, int):
            return output == expected
        return math.isclose(output, expected, rel_tol=1e-6, abs_tol=1e-6)
    if isinstance(output, list) and isinstance(expected, list):
        return len(output) == len(expected) and all(map(same, output, expected))
    if isinstance(output, dict) and isinstance(expected, dict):
        return output.keys() == expected.keys() and all(same(output[k], expected[k]) for k in expected)
    return type(output) is type(expected) and output == expected


def run_local(submission, function, args, timeout):
    """Run one case in a separate process on this computer."""
    command = [sys.executable, "-I", str(RUNNER), str(submission), function]
    return subprocess.run(command, input=args, capture_output=True, text=True, timeout=timeout, env=CLEAN_ENV)


def run_docker(submission, function, args, timeout):
    """Run one case in a locked container: no network, no writing, limited memory, processors and processes."""
    name = f"evaluator-{uuid.uuid4().hex}"
    command = [
        "docker", "run", "--rm", "-i", "--name", name, "--network", "none", "--read-only", "--user", "65534",
        "--memory", "256m", "--memory-swap", "256m", "--cpus", "1", "--pids-limit", "64",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "-v", f"{RUNNER}:/runner.py:ro", "-v", f"{submission}:/submission.py:ro",
        IMAGE, "timeout", "-s", "KILL", str(timeout), "python", "-I", "/runner.py", "/submission.py", function,
    ]
    try:
        # The inner limit stops the submission. This longer one also covers a slow container start.
        return subprocess.run(command, input=args, capture_output=True, text=True, timeout=timeout + 30)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        raise


def run_case(problem, case, submission, docker=False):
    """Run and judge one test case."""
    timeout = problem.get("timeout", 2)
    result = {"name": case["name"], "points": case.get("points", 1), "ms": None, "expected": case["expected"], "output": None}
    try:
        done = (run_docker if docker else run_local)(submission, problem["function"], json.dumps(case["args"]), timeout)
    except subprocess.TimeoutExpired:
        return {**result, "status": "timeout"}
    if docker and done.returncode == 137:
        return {**result, "status": "timeout", "output": "Stopped: too slow or out of memory"}
    if docker and done.returncode == 125:  # Docker itself failed, so this is not the submission's fault
        raise RuntimeError(done.stderr.strip())
    try:
        answer = json.loads(done.stdout)
    except ValueError:
        return {**result, "status": "error", "output": "Stopped without an answer"}
    if "error" in answer:
        return {**result, "status": "error", "output": answer["error"]}
    status = "pass" if same(answer["output"], case["expected"]) else "fail"
    return {**result, "status": status, "output": answer["output"], "ms": answer["ms"]}


def evaluate(problem, submissions, docker=False, workers=None):
    """Score every submission out of 100. Returns the reports, best first."""
    submissions = [Path(s).resolve() for s in submissions]
    jobs = [(submission, case) for submission in submissions for case in problem["cases"]]
    with ThreadPoolExecutor(workers or os.cpu_count()) as pool:
        results = list(pool.map(lambda job: run_case(problem, job[1], job[0], docker), jobs))

    reports, size = [], len(problem["cases"])
    for i, submission in enumerate(submissions):
        cases = results[i * size:(i + 1) * size]
        earned = sum(c["points"] for c in cases if c["status"] == "pass")
        reports.append({
            "submission": submission.name,
            "score": math.floor(100 * earned / sum(c["points"] for c in cases)),  # 100 only if every case passed
            "passed": sum(c["status"] == "pass" for c in cases),
            "total": size,
            "ms": round(sum(c["ms"] or 0 for c in cases), 2),
            "cases": cases,
        })
    return sorted(reports, key=lambda r: (-r["score"], r["submission"]))


def load_problem(path):
    problem = json.loads(Path(path).read_text(encoding="utf-8"))
    if not problem.get("function") or not problem.get("cases"):
        raise ValueError(f"{path} needs a function name and at least one test case")
    return problem


def main():
    parser = argparse.ArgumentParser(description="Score and rank Python submissions.")
    parser.add_argument("problem", help="JSON file with the test cases")
    parser.add_argument("submissions", help="a Python file, or a folder of them")
    parser.add_argument("--docker", action="store_true", help="run every case in a locked Docker container")
    parser.add_argument("--html", metavar="FILE", help="also write a web page report")
    parser.add_argument("--json", metavar="FILE", help="also write the full results as JSON")
    options = parser.parse_args()

    path = Path(options.submissions)
    files = sorted(path.glob("*.py")) if path.is_dir() else [path]
    if not files or not all(f.is_file() for f in files):
        parser.error(f"no Python file found at {path}")
    try:
        problem = load_problem(options.problem)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    reports = evaluate(problem, files, options.docker)
    print(to_text(problem, reports))
    if options.html:
        Path(options.html).write_text(to_html(problem, reports), encoding="utf-8")
    if options.json:
        Path(options.json).write_text(json.dumps(reports, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

"""Run a Python submission against test cases and score it.

Usage: python evaluator.py problems/two_sum.json submissions/two_sum_good.py
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

RUNNER = Path(__file__).with_name("runner.py")


def run_case(submission, function, args, timeout):
    """Run one test case in its own process. Return (status, output, seconds)."""
    start = time.perf_counter()
    try:
        done = subprocess.run(
            [sys.executable, str(RUNNER), str(submission), function],
            input=json.dumps(args),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return "timeout", None, timeout
    seconds = time.perf_counter() - start
    if done.returncode != 0:
        lines = done.stderr.strip().splitlines()
        return "error", lines[-1] if lines else "unknown error", seconds
    return "ok", json.loads(done.stdout), seconds


def evaluate(problem, submission):
    """Return a report with one result per test case and a score out of 100."""
    results = []
    for case in problem["cases"]:
        status, output, seconds = run_case(
            submission, problem["function"], case["args"], problem.get("timeout", 2)
        )
        if status == "ok":
            status = "pass" if output == case["expected"] else "fail"
        results.append(
            {
                "name": case["name"],
                "status": status,
                "expected": case["expected"],
                "output": output,
                "seconds": round(seconds, 3),
            }
        )
    passed = sum(r["status"] == "pass" for r in results)
    return {
        "submission": Path(submission).name,
        "passed": passed,
        "total": len(results),
        "score": round(100 * passed / len(results)),
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Score a Python submission.")
    parser.add_argument("problem", help="JSON file with the test cases")
    parser.add_argument("submission", help="Python file to score")
    options = parser.parse_args()

    problem = json.loads(Path(options.problem).read_text(encoding="utf-8"))
    report = evaluate(problem, options.submission)

    print(f"{report['submission']}: {report['score']}/100")
    for r in report["results"]:
        line = f"  {r['status'].upper():8}{r['name']} ({r['seconds']}s)"
        if r["status"] in ("fail", "error"):
            line += f"  expected {r['expected']}, got {r['output']}"
        print(line)


if __name__ == "__main__":
    main()

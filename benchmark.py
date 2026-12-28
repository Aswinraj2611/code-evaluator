"""Check the evaluator itself on the HumanEval problems.

1. Every reference solution must score 100.
2. One small bug at a time is put into each reference solution, and the evaluator should notice it.

Usage: python benchmark.py [--write]
"""
import ast
import sys
import tempfile
from collections import Counter
from pathlib import Path

from evaluator import evaluate, load_problem

HERE = Path(__file__).parent
SWAPS = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
    ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.And: ast.Or, ast.Or: ast.And,
}
BUGS_PER_PROBLEM = 3


def places(tree):
    """Every spot in the code where a small bug can be made: (kind of bug, function that makes it)."""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAPS:
            found.append(("wrong comparison", lambda n=node: n.ops.__setitem__(0, SWAPS[type(n.ops[0])]())))
        elif isinstance(node, (ast.BinOp, ast.BoolOp)) and type(node.op) in SWAPS:
            kind = "wrong and/or" if isinstance(node, ast.BoolOp) else "wrong arithmetic"
            found.append((kind, lambda n=node: setattr(n, "op", SWAPS[type(n.op)]())))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            found.append(("number off by one", lambda n=node: setattr(n, "value", n.value + 1)))
    return found


def make_bugs(code):
    """Return up to BUGS_PER_PROBLEM copies of the code, each with one bug, spread over the whole code."""
    total = len(places(ast.parse(code)))
    chosen = sorted({i * total // BUGS_PER_PROBLEM for i in range(BUGS_PER_PROBLEM)}) if total else []
    bugs = []
    for index in chosen:
        tree = ast.parse(code)
        kind, apply = places(tree)[index]
        apply()
        bugs.append((kind, ast.unparse(tree)))
    return bugs


def main():
    files = sorted((HERE / "problems/humaneval").glob("*.json"))
    wrong_references, made, caught, missed, cases = [], Counter(), Counter(), [], 0
    with tempfile.TemporaryDirectory() as folder:
        for number, file in enumerate(files):
            problem = load_problem(file)
            cases += len(problem["cases"])
            bugs = make_bugs(problem["reference"])
            versions = [Path(folder) / f"{number}_{i}.py" for i in range(len(bugs) + 1)]
            for path, code in zip(versions, [problem["reference"], *(code for _, code in bugs)]):
                path.write_text(code, encoding="utf-8")
            scores = {r["submission"]: r["score"] for r in evaluate(problem, versions)}
            if scores[versions[0].name] != 100:
                wrong_references.append(problem["title"])
            for path, (kind, _) in zip(versions[1:], bugs):
                made[kind] += 1
                if scores[path.name] < 100:
                    caught[kind] += 1
                else:
                    missed.append(f"{problem['title']} ({kind})")

    total, found = sum(made.values()), sum(caught.values())
    lines = [
        "# Benchmark results", "",
        "Written by `python benchmark.py --write`.", "",
        f"- Problems: {len(files)}, with {cases} test cases",
        f"- Reference solutions that scored 100: {len(files) - len(wrong_references)} of {len(files)}",
        f"- Seeded bugs caught: {found} of {total} ({100 * found / total:.1f}%)", "",
        "| Kind of bug | Made | Caught |", "|---|---|---|",
        *(f"| {kind} | {made[kind]} | {caught[kind]} |" for kind in sorted(made)), "",
        "## Bugs not caught", "",
        "Either the change does not alter the answer, or the dataset has no test case for it.", "",
        *(f"- {name}" for name in missed),
    ]
    text = "\n".join(lines) + "\n"
    print(text)
    if "--write" in sys.argv:
        (HERE / "BENCHMARK.md").write_text(text, encoding="utf-8", newline="\n")
    if wrong_references:
        sys.exit("These reference solutions did not score 100: " + ", ".join(wrong_references))


if __name__ == "__main__":
    main()

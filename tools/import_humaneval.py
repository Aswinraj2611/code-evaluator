"""Convert the HumanEval dataset into this tool's problem files.

Usage: python tools/import_humaneval.py HumanEval.jsonl.gz problems/humaneval
Dataset: https://github.com/openai/human-eval (MIT License)
"""
import ast
import gzip
import json
import sys
from pathlib import Path


def is_plain(value):
    """True if JSON keeps the value unchanged. A tuple, for example, would turn into a list."""
    if isinstance(value, list):
        return all(map(is_plain, value))
    if isinstance(value, dict):
        return all(isinstance(k, str) and is_plain(v) for k, v in value.items())
    return value is None or isinstance(value, (str, int, float))


def read_cases(test_code):
    """Collect the tests written as: assert candidate(<values>) == <value>. Others are left out."""
    cases = []
    for node in ast.walk(ast.parse(test_code)):
        try:
            compare = node.test
            if compare.left.func.id != "candidate" or not isinstance(compare.ops[0], ast.Eq):
                continue
            args = [ast.literal_eval(a) for a in compare.left.args]
            expected = json.loads(json.dumps(ast.literal_eval(compare.comparators[0])))
        except (AttributeError, ValueError, TypeError):
            continue
        if is_plain(args):
            cases.append({"name": f"test {len(cases) + 1}", "args": args, "expected": expected})
    return cases


def main():
    source, folder = sys.argv[1], Path(sys.argv[2])
    count = 0
    with gzip.open(source, "rt", encoding="utf-8") as file:
        for row in map(json.loads, file):
            cases = read_cases(row["test"])
            if len(cases) < 3:
                continue
            number = int(row["task_id"].split("/")[1])
            problem = {
                "title": f"{row['task_id']}: {row['entry_point']}",
                "function": row["entry_point"],
                "timeout": 5,
                "cases": cases,
                "reference": row["prompt"] + row["canonical_solution"],
            }
            name = f"{number:03}_{row['entry_point']}.json"
            (folder / name).write_text(json.dumps(problem, indent=1), encoding="utf-8", newline="\n")
            count += 1
    print(f"Wrote {count} problems")


if __name__ == "__main__":
    main()

# Code Evaluator

[![Tests](https://github.com/Aswinraj2611/code-evaluator/actions/workflows/tests.yml/badge.svg)](https://github.com/Aswinraj2611/code-evaluator/actions/workflows/tests.yml)

Runs Python submissions against test cases, scores each one out of 100 and ranks them. Built with Python only, no other packages.

![A report that ranks eight sample submissions](docs/report.jpg)

## Results

Checked on 149 problems with 1,044 test cases from [HumanEval](https://github.com/openai/human-eval), a public dataset by OpenAI:

- All 149 reference solutions scored 100.
- 366 bugs were put into those solutions, one at a time. The evaluator caught 328 of them (89.6%).

[BENCHMARK.md](BENCHMARK.md) lists every bug that was not caught. Run `python benchmark.py` to repeat the check. It takes a few minutes.

## What it does

- **One process per test case:** a crash or an endless loop costs that case only.
- **Clear reasons:** shows the wrong answer, the error or the timeout for each failed case.
- **Points:** a harder test case can count for more.
- **Fair comparison:** allows tiny differences between decimal numbers, but `True` is not accepted for `1`.
- **Reports:** terminal, web page (`--html`) or JSON (`--json`).
- **Docker mode:** `--docker` runs each case with no network, no file writing and limited memory, processor and processes.

## Run

    python evaluator.py problems/two_sum.json submissions/two_sum --html report.html

The second path can be one file or a folder. Needs Python 3.9 or later.

## Add a problem

    {
      "title": "Double",
      "function": "double",
      "timeout": 2,
      "cases": [
        {"name": "small", "args": [2], "expected": 4},
        {"name": "large", "args": [1000000], "expected": 2000000, "points": 3}
      ]
    }

## Test

    python -m unittest

GitHub runs the tests on every push, once normally and once in Docker mode, and then the benchmark.

## Data

- `problems/humaneval/` is converted from HumanEval by `tools/import_humaneval.py`, under its [MIT License](problems/humaneval/LICENSE). 15 of the 164 problems are left out, because fewer than three of their tests can be written as JSON.
- `submissions/two_sum/` holds sample submissions written for this project. Six of the eight have a deliberate mistake.

## Limits

Without `--docker`, a submission can read files on your computer, so run only code that you trust. Docker mode is much safer but not a guarantee against hostile code.

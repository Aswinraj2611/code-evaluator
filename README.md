# Code Evaluator

A command-line tool that runs a Python submission against test cases and gives it a score out of 100.
Each test case runs in its own process, so a crash or an endless loop does not stop the evaluation.

## Run

    python evaluator.py problems/two_sum.json submissions/two_sum_good.py
    python evaluator.py problems/two_sum.json submissions/two_sum_buggy.py

## Test

    python -m unittest

Needs Python 3.9 or later and no other packages.

## Limits

This is not a security sandbox. Run only code that you trust.

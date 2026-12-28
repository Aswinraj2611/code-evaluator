"""Load one submission, call its function once and print the answer as JSON.

The evaluator starts this file in a new process for every test case.
"""
import importlib.util
import json
import os
import sys
import time


def run(path, function, args):
    try:
        spec = importlib.util.spec_from_file_location("submission", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        start = time.perf_counter()
        output = getattr(module, function)(*args)
        milliseconds = round((time.perf_counter() - start) * 1000, 2)
        return json.dumps({"output": output, "ms": milliseconds})
    except BaseException as error:  # also catches sys.exit() in a submission
        return json.dumps({"error": f"{type(error).__name__}: {error}"[:200]})


def main():
    args = json.load(sys.stdin)
    # Keep the real output for the answer. Whatever the submission prints is thrown away.
    answer = os.fdopen(os.dup(1), "w")
    nowhere = os.open(os.devnull, os.O_WRONLY)
    os.dup2(nowhere, 1)
    os.dup2(nowhere, 2)
    answer.write(run(sys.argv[1], sys.argv[2], args))
    answer.flush()
    os._exit(0)  # do not wait for threads that the submission left running


if __name__ == "__main__":
    main()

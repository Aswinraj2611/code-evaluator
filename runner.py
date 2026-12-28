"""Load one submission, call its function and print the result as JSON."""
import contextlib
import importlib.util
import json
import sys


def main():
    path, function = sys.argv[1], sys.argv[2]
    args = json.load(sys.stdin)
    # Send the submission's own print() calls to stderr, so stdout holds only the result.
    with contextlib.redirect_stdout(sys.stderr):
        spec = importlib.util.spec_from_file_location("submission", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = getattr(module, function)(*args)
    print(json.dumps(result))


if __name__ == "__main__":
    main()

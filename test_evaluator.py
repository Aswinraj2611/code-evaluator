import tempfile
import unittest
from pathlib import Path

from evaluator import evaluate

PROBLEM = {
    "function": "double",
    "timeout": 2,
    "cases": [{"name": "two", "args": [2], "expected": 4}],
}


class EvaluatorTest(unittest.TestCase):
    def status_of(self, code):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "submission.py"
            path.write_text(code, encoding="utf-8")
            return evaluate(PROBLEM, path)["results"][0]["status"]

    def test_correct_code_passes(self):
        self.assertEqual(self.status_of("def double(x): return x * 2"), "pass")

    def test_wrong_answer_fails(self):
        self.assertEqual(self.status_of("def double(x): return x + 1"), "fail")

    def test_crash_is_an_error(self):
        self.assertEqual(self.status_of("def double(x): return x / 0"), "error")

    def test_endless_loop_times_out(self):
        self.assertEqual(self.status_of("def double(x):\n while True: pass"), "timeout")

    def test_print_does_not_break_the_result(self):
        code = "def double(x):\n print('hi')\n return x * 2"
        self.assertEqual(self.status_of(code), "pass")


if __name__ == "__main__":
    unittest.main()

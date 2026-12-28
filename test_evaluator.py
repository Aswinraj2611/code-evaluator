import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from benchmark import make_bugs
from evaluator import evaluate, load_problem, same
from report import to_html, to_text

HERE = Path(__file__).parent
DOUBLE = {"title": "Double", "function": "double", "timeout": 2, "cases": [{"name": "two", "args": [2], "expected": 4}]}
# Set to 1 to run the same tests inside Docker.
DOCKER = os.environ.get("TEST_DOCKER") == "1"


class EvaluatorTest(unittest.TestCase):
    def report(self, code, problem=DOUBLE):
        with tempfile.TemporaryDirectory() as folder:
            os.chmod(folder, 0o755)
            path = Path(folder) / "submission.py"
            path.write_text(code, encoding="utf-8")
            return evaluate(problem, [path], DOCKER)[0]

    def check(self, code, status, output=None):
        case = self.report(code)["cases"][0]
        self.assertEqual(case["status"], status)
        if output:
            self.assertIn(output, case["output"])

    def test_correct_code_passes(self):
        self.check("def double(x): return x * 2", "pass")

    def test_wrong_answer_fails(self):
        self.check("def double(x): return x + 1", "fail")

    def test_crash_is_an_error(self):
        self.check("def double(x): return x / 0", "error", "ZeroDivisionError")

    def test_broken_file_is_an_error(self):
        self.check("def double(x) return x", "error", "SyntaxError")

    def test_missing_function_is_an_error(self):
        self.check("def triple(x): return x", "error", "double")

    def test_endless_loop_times_out(self):
        self.check("def double(x):\n while True: pass", "timeout")

    def test_printing_does_not_change_the_result(self):
        self.check("import os, sys\ndef double(x):\n print(4)\n os.write(1, b'{}')\n return x * 2", "pass")

    def test_leaving_early_is_an_error(self):
        self.check("import sys\ndef double(x): sys.exit(0)", "error", "SystemExit")
        self.check("import os\ndef double(x): os._exit(0)", "error", "Stopped without an answer")

    def test_submission_cannot_see_environment_variables(self):
        os.environ["EVALUATOR_SECRET"] = "4"
        self.addCleanup(os.environ.pop, "EVALUATOR_SECRET")
        self.check("import os\ndef double(x): return int(os.environ['EVALUATOR_SECRET'])", "error", "KeyError")

    def test_points_decide_the_score(self):
        problem = {**DOUBLE, "cases": [
            {"name": "easy", "args": [2], "expected": 4, "points": 1},
            {"name": "hard", "args": [3], "expected": 6, "points": 3},
        ]}
        self.assertEqual(self.report("def double(x): return 4", problem)["score"], 25)

    @unittest.skipUnless(DOCKER, "needs Docker")
    def test_docker_blocks_network_files_and_memory(self):
        self.check("import socket\ndef double(x): socket.create_connection(('1.1.1.1', 53), 1)", "error", "OSError")
        self.check("def double(x): open('/tmp/file', 'w')", "error", "OSError")
        self.check("def double(x): return len(bytearray(10 ** 9))", "timeout")


class ReportTest(unittest.TestCase):
    def test_sample_submissions_are_ranked(self):
        problem = load_problem(HERE / "problems/two_sum.json")
        reports = evaluate(problem, (HERE / "submissions/two_sum").glob("*.py"), DOCKER)
        scores = {r["submission"]: r["score"] for r in reports}
        self.assertEqual(list(scores)[:2], ["brute_force.py", "hash_map.py"])
        self.assertEqual((scores["hash_map.py"], scores["no_answer_crash.py"], scores["syntax_error.py"]), (100, 80, 0))
        self.assertIn("SyntaxError", to_text(problem, reports))

    def test_web_page_escapes_what_a_submission_returns(self):
        case = {"name": "x", "status": "fail", "expected": 1, "output": "<script>"}
        report = {"submission": "a.py", "score": 0, "passed": 0, "total": 1, "ms": 0, "cases": [case]}
        self.assertNotIn("<script>", to_html(DOUBLE, [report]))

    def test_command_writes_json(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "result.json"
            subprocess.run([sys.executable, "evaluator.py", "problems/two_sum.json", "submissions/two_sum/hash_map.py",
                            "--json", str(target)], cwd=HERE, check=True, capture_output=True)
            self.assertEqual(json.loads(target.read_text())[0]["score"], 100)


class CompareTest(unittest.TestCase):
    def test_values(self):
        for output, expected, result in [
            (0.1 + 0.2, 0.3, True), (2, 2.0, True), (2.1, 2, False), (True, 1, False), ([1, [2.0]], [1, [2]], True),
            ([1], [1, 2], False), ({"a": 1}, {"a": 1}, True), ({"a": 1}, {"b": 1}, False), ("1", 1, False), (None, None, True),
        ]:
            with self.subTest(output=output, expected=expected):
                self.assertEqual(same(output, expected), result)

    def test_each_seeded_bug_changes_the_code(self):
        code = "def f(a, b):\n    return a < b and a + 1 > 0"
        bugs = make_bugs(code)
        self.assertEqual(len({text for _, text in bugs} - {code}), 3)


if __name__ == "__main__":
    unittest.main()

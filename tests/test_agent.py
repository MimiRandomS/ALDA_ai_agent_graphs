import unittest
from unittest.mock import patch, MagicMock
from agent.runner import run_code, evaluate
from agent.solver import get_solution_code, get_resolution


# ─── runner tests ────────────────────────────────────────────────────────────

class TestRunCode(unittest.TestCase):

    def test_simple_print(self):
        """Code prints exactly the expected output."""
        code = "print('hello')"
        result = run_code(code, "")
        self.assertEqual(result, "hello")

    def test_reads_stdin(self):
        """Code reads from stdin correctly."""
        code = "n = int(input())\nprint(n * 2)"
        result = run_code(code, "5")
        self.assertEqual(result, "10")

    def test_runtime_error_returns_error_string(self):
        """A runtime exception in the code returns a string starting with ERROR:."""
        code = "print(1 / 0)"
        result = run_code(code, "")
        self.assertTrue(result.startswith("ERROR:"))

    def test_empty_output(self):
        """Code that prints nothing returns an empty string."""
        code = "x = 1 + 1"
        result = run_code(code, "")
        self.assertEqual(result, "")


class TestEvaluate(unittest.TestCase):

    def test_all_passed(self):
        """All test cases pass correctly."""
        code = "print(int(input()) * 2)"
        test_cases = [
            {"input": "3", "expected_output": "6"},
            {"input": "5", "expected_output": "10"},
        ]
        results, all_passed = evaluate(code, test_cases)
        self.assertTrue(all_passed)
        self.assertTrue(all(r["passed"] for r in results))

    def test_some_failed(self):
        """all_passed is False if at least one test case fails."""
        code = "print(int(input()) * 2)"
        test_cases = [
            {"input": "3", "expected_output": "6"},
            {"input": "5", "expected_output": "99"},
        ]
        results, all_passed = evaluate(code, test_cases)
        self.assertFalse(all_passed)
        self.assertTrue(results[0]["passed"])
        self.assertFalse(results[1]["passed"])

    def test_result_structure(self):
        """Each result dict contains all expected keys."""
        code = "print('YES')"
        test_cases = [{"input": "", "expected_output": "YES"}]
        results, _ = evaluate(code, test_cases)
        self.assertIn("test_case", results[0])
        self.assertIn("input", results[0])
        self.assertIn("expected", results[0])
        self.assertIn("output", results[0])
        self.assertIn("passed", results[0])

    def test_empty_test_cases(self):
        """Empty test case list returns all_passed as True."""
        results, all_passed = evaluate("print('x')", [])
        self.assertEqual(results, [])
        self.assertTrue(all_passed)


# ─── mock helpers ─────────────────────────────────────────────────────────────

MOCK_SOLUTION = {
    "algorithm": "BFS",
    "approach": "Use BFS from node 1 and check if node N is reachable.",
    "complexity": {"time": "O(V + E)", "space": "O(V)"},
    "code": (
        "from collections import deque\n"
        "import sys\n"
        "def solve(input_data):\n"
        "    lines = input_data.strip().split('\\n')\n"
        "    n, m = map(int, lines[0].split())\n"
        "    graph = {i: [] for i in range(1, n+1)}\n"
        "    for i in range(1, m+1):\n"
        "        u, v = map(int, lines[i].split())\n"
        "        graph[u].append(v)\n"
        "        graph[v].append(u)\n"
        "    visited = set()\n"
        "    queue = deque([1])\n"
        "    while queue:\n"
        "        node = queue.popleft()\n"
        "        if node == n: return 'YES'\n"
        "        if node in visited: continue\n"
        "        visited.add(node)\n"
        "        for nb in graph[node]: queue.append(nb)\n"
        "    return 'NO'\n"
        "data = sys.stdin.read()\n"
        "print(solve(data))\n"
    )
}

MOCK_FIXED_SOLUTION = {
    "algorithm": "BFS",
    "approach": "Previous solution returned WRONG unconditionally. Fixed by implementing actual BFS traversal.",
    "complexity": {"time": "O(V + E)", "space": "O(V)"},
    "code": MOCK_SOLUTION["code"]
}


def _make_mock_response(payload: dict) -> MagicMock:
    """Build a MagicMock that mimics an Anthropic API response with JSON content."""
    import json
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text=json.dumps(payload))]
    return mock_response


# ─── solver tests (mocked API) ───────────────────────────────────────────────

class TestGetSolutionCode(unittest.TestCase):

    @patch("agent.solver.client")
    def test_returns_dict(self, mock_client):
        """Response from Claude is parsed into a dict."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_SOLUTION)
        result = get_solution_code("some problem")
        self.assertIsInstance(result, dict)

    @patch("agent.solver.client")
    def test_has_required_keys(self, mock_client):
        """Response dict contains all required keys."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_SOLUTION)
        result = get_solution_code("some problem")
        for key in ["algorithm", "approach", "complexity", "code"]:
            self.assertIn(key, result)

    @patch("agent.solver.client")
    def test_complexity_has_time_and_space(self, mock_client):
        """Complexity field contains both time and space keys."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_SOLUTION)
        result = get_solution_code("some problem")
        self.assertIn("time", result["complexity"])
        self.assertIn("space", result["complexity"])

    @patch("agent.solver.client")
    def test_code_is_runnable(self, mock_client):
        """Generated code runs without errors on a valid input."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_SOLUTION)
        result = get_solution_code("some problem")
        output = run_code(result["code"], "4 4\n1 2\n2 3\n3 4\n1 3")
        self.assertFalse(output.startswith("ERROR:"))

    @patch("agent.solver.client")
    def test_code_output_is_yes(self, mock_client):
        """Generated code returns YES when a path exists."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_SOLUTION)
        result = get_solution_code("some problem")
        output = run_code(result["code"], "4 4\n1 2\n2 3\n3 4\n1 3")
        self.assertEqual(output, "YES")


class TestGetResolution(unittest.TestCase):

    BROKEN_CODE = "print('WRONG')"

    @patch("agent.solver.client")
    def test_returns_dict(self, mock_client):
        """Autocorrection response is parsed into a dict."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_FIXED_SOLUTION)
        result = get_resolution("some problem", self.BROKEN_CODE, "expected YES got WRONG")
        self.assertIsInstance(result, dict)

    @patch("agent.solver.client")
    def test_has_required_keys(self, mock_client):
        """Corrected response dict contains all required keys."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_FIXED_SOLUTION)
        result = get_resolution("some problem", self.BROKEN_CODE, "expected YES got WRONG")
        for key in ["algorithm", "approach", "complexity", "code"]:
            self.assertIn(key, result)

    @patch("agent.solver.client")
    def test_fixed_code_is_runnable(self, mock_client):
        """Corrected code runs without errors on a valid input."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_FIXED_SOLUTION)
        result = get_resolution("some problem", self.BROKEN_CODE, "expected YES got WRONG")
        output = run_code(result["code"], "4 4\n1 2\n2 3\n3 4\n1 3")
        self.assertFalse(output.startswith("ERROR:"))

    @patch("agent.solver.client")
    def test_approach_mentions_fix(self, mock_client):
        """Approach field is not empty and explains what was corrected."""
        mock_client.messages.create.return_value = _make_mock_response(MOCK_FIXED_SOLUTION)
        result = get_resolution("some problem", self.BROKEN_CODE, "expected YES got WRONG")
        self.assertGreater(len(result.get("approach", "")), 10)


if __name__ == "__main__":
    unittest.main()
import json
import os
from agent.solver import get_solution_code, get_resolution
from agent.runner import evaluate


def load_problem(path: str) -> dict:
    """
    Load a problem from a JSON file.
    :param path: path to the JSON file of the problem
    :return: dict with keys: title, description, test_cases
    """
    with open(path, "r") as f:
        return json.load(f)


def format_problem_text(problem: dict) -> str:
    """
    Format the problem as plain text to send to Gemini.
    :param problem: dict loaded from the JSON
    :return: string with title and description
    """
    return f"Title: {problem['title']}\n\nDescription:\n{problem['description']}"


def run_problem(problem: dict) -> None:
    """
    Execute the complete workflow for a problem:
    Generate a solution, run test cases, and if it fails, attempt to self-correct once.
    :param problem: dict with keys: title, description, test_cases
    """
    problem_text = format_problem_text(problem)

    print(f"🧠 Solving: {problem['title']}\n")

    solution = get_solution_code(problem_text)

    if solution.get("algorithm") == "UNKNOWN":
        print("❌ Initial solution failed: LLM response was malformed. Skipping problem.\n")
        print("=" * 50 + "\n")
        return

    print(f"📌 Algorithm : {solution.get('algorithm', 'N/A')}")
    print(f"📖 Approach  : {solution.get('approach', 'N/A')}")
    print(f"⏱  Complexity: T={solution.get('complexity', {}).get('time', '?')}  "
          f"S={solution.get('complexity', {}).get('space', '?')}\n")

    code = solution.get("code", "")
    print("💻 Generated Code:\n")
    print(code)
    print()

    results, all_passed = evaluate(code, problem["test_cases"])

    for r in results:
        print(f"  Test {r['test_case']}: {'✅ PASSED' if r['passed'] else '❌ FAILED'}")
        if not r["passed"]:
            print(f"    Input   : {r['input']}")
            print(f"    Expected: {r['expected']}")
            print(f"    Got     : {r['output']}")

    if not all_passed:
        failed = [r for r in results if not r["passed"]]
        error_summary = "\n".join(
            f"Test {r['test_case']}: expected '{r['expected']}', got '{r['output']}'"
            for r in failed
        )

        print("\n🔁 Attempting autocorrection...\n")

        fixed = get_resolution(problem_text, code, error_summary)

        if fixed.get("algorithm") == "UNKNOWN":
            print("❌ Autocorrection failed: LLM response was malformed. Manual review needed.\n")
            print("=" * 50 + "\n")
            return

        print(f"📌 Fixed Algorithm : {fixed.get('algorithm', 'N/A')}")
        print(f"📖 Fixed Approach  : {fixed.get('approach', 'N/A')}\n")

        fixed_code = fixed.get("code", "")
        print("💻 Fixed Code:\n")
        print(fixed_code)
        print()

        fixed_results, fixed_all_passed = evaluate(fixed_code, problem["test_cases"])

        for r in fixed_results:
            print(f"  Test {r['test_case']} (fixed): {'✅ PASSED' if r['passed'] else '❌ FAILED'}")
            if not r["passed"]:
                print(f"    Expected: {r['expected']}")
                print(f"    Got     : {r['output']}")

        if fixed_all_passed:
            print("\n✅ Autocorrection successful!\n")
        else:
            print("\n❌ Autocorrection failed. Manual review needed.\n")
    else:
        print("\n✅ All test cases passed!\n")

    print("=" * 50 + "\n")


def main():
    """
    Walk through the problems/ folder in alphabetical order and run each problem.
    """
    problems_dir = "problems"
    problem_files = sorted([
        f for f in os.listdir(problems_dir)
        if f.endswith(".json")
    ])

    if not problem_files:
        print("⚠️  No problems found in /problems folder.")
        return

    print(f"📂 Found {len(problem_files)} problem(s)\n" + "=" * 50 + "\n")

    for filename in problem_files:
        path = os.path.join(problems_dir, filename)
        problem = load_problem(path)
        run_problem(problem)


if __name__ == "__main__":
    main()
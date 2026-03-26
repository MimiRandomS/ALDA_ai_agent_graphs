import os
import re
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

model_gemini = "gemini-2.5-flash"


def _call_gemini(prompt: str) -> dict:
    """
    Send a prompt to Gemini and parse the JSON response.
    :param prompt: full prompt string to send
    :return: parsed dict from Gemini's response
    """
    response = client.models.generate_content(
        model=model_gemini,
        contents=prompt
    )
    text = response.text

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError(f"No valid JSON in response: {text}")


def get_solution_code(problem_text: str) -> dict:
    """
    Call Gemini with the text of a graph problem and return a dict with the
    structured solution: algorithm used, approach, complexity, and code.
    :param problem_text: problem statement in plain text
    :return: dict with keys: algorithm, approach, complexity, code
    """
    prompt = f"""
        You are an expert competitive programmer specialized in graph algorithms.

        Solve the following problem and respond ONLY with a valid JSON object.
        Do not include any text outside the JSON. Do not use markdown or code blocks.

        The JSON must have exactly these fields:
        - "algorithm": name of the algorithm used (e.g. "BFS", "Dijkstra", "DFS")
        - "approach": 2-3 sentences explaining the strategy
        - "complexity": object with "time" and "space" in Big-O notation
        - "code": complete Python solution as a string. The code MUST follow this exact structure:
                  1. Import only standard libraries (sys, collections, etc.)
                  2. Read ALL input at once using: data = sys.stdin.read().split()
                  3. Parse the input from the data list using an index pointer
                  4. Print the result using print()
                  5. Do NOT define any function called solve() or main()
                  6. The code must run as a standalone script from top to bottom

        Problem:
        {problem_text}
        """
    return _call_gemini(prompt)


def get_resolution(problem_text: str, failed_code: str, error: str) -> dict:
    """
    Call Gemini with the failed code and the error received to generate a corrected version.
    Return the same JSON format as get_solution_code.
    :param problem_text: original problem statement
    :param failed_code: Python code that was executed and failed
    :param error: error message or description of the failure (exception, incorrect output, etc.)
    :return: dict with keys: algorithm, approach, complexity, code
    """
    prompt = f"""
    You are an expert competitive programmer specialized in graph algorithms.

    A previous attempt to solve the problem below produced incorrect results.
    Analyze the error, fix the code, and respond ONLY with a valid JSON object.
    Do not include any text outside the JSON. Do not use markdown or code blocks.

    The JSON must have exactly these fields:
    - "algorithm": name of the algorithm used (e.g. "BFS", "Dijkstra", "DFS")
    - "approach": 2-3 sentences explaining what was wrong and how you fixed it
    - "complexity": object with "time" and "space" in Big-O notation
    - "code": corrected Python solution as a string. The code must define a
              function solve(input_data: str) -> str that receives the problem
              input as a plain string and returns the expected output as a string.

    Problem:
    {problem_text}

    Failed code:
    {failed_code}

    Error or wrong output:
    {error}
    """
    return _call_gemini(prompt)


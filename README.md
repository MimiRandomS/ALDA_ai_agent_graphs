# 🤖 AI Agent / Solver — Graph Problems

An AI-powered agent that automatically solves competitive programming graph problems. Given a problem statement, the agent generates a Python solution, runs it against test cases, and attempts self-correction if the first attempt fails.

Part of the **Algorithm Analysis and Design (ALDA)** course at Escuela Colombiana de Ingeniería Julio Garavito.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [How It Works](#-how-it-works)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [Testing](#-testing)
- [Supported Graph Problems](#-supported-graph-problems)
- [Known Limitations](#-known-limitations)
- [Dependencies](#-dependencies)
- [Contact](#-contact)

---

## 🎯 Overview

This project implements an **AI Agent** that solves graph algorithm problems end-to-end:

- ✅ Receives a problem in plain text (competitive programming format)
- ✅ Identifies the appropriate graph algorithm (BFS, DFS, Dijkstra, etc.)
- ✅ Generates a complete Python solution with complexity analysis
- ✅ Executes the solution against predefined test cases
- ✅ Self-corrects once if the first solution fails

---

## ⚙️ How It Works

```
Input (problem JSON)
        ↓
Gemini generates solution
(algorithm + approach + complexity + code)
        ↓
Runner executes the code against test cases
        ↓
All passed? → Done ✅
Failed?     → Gemini analyzes the error and generates a fixed solution
                ↓
             Runner executes the fixed code
                ↓
             Report final result
```

The agent returns a structured JSON response for every problem:

```json
{
  "algorithm": "DFS",
  "approach": "Use DFS with three node states...",
  "complexity": {
    "time": "O(V + E)",
    "space": "O(V)"
  },
  "code": "import sys\n..."
}
```

---

## 📁 Project Structure

```
ALDA_ai_agent_graphs/
│
├── agent/
│   ├── solver.py       # Calls Gemini API, parses structured JSON response
│   └── runner.py       # Executes generated code and evaluates test cases
│
├── problems/           # Problem definitions + test cases
│   └── problem_01.json
│
├── tests/
│   └── test_agent.py   # Unit tests (runner: real code, solver: mocks)
│
├── main.py             # Entry point — runs all problems in order
├── requirements.txt
├── .env                # API key (not committed)
└── README.md
```

---

## 🚀 Installation

### Prerequisites
- Python 3.8+
- pip
- A Gemini API key (free at [aistudio.google.com](https://aistudio.google.com))

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/MimiRandomS/ALDA_ai_agent_graphs
cd ALDA_ai_agent_graphs
```

2. **Create virtual environment (recommended)**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure your API key**

Create a `.env` file in the root of the project:
```
GEMINI_API_KEY=your_api_key_here
```

Get your free API key at [aistudio.google.com](https://aistudio.google.com) → **Get API key**.

---

## 💻 Usage

### Run all problems

```bash
python main.py
```

The agent processes every `.json` file inside `/problems/` in alphabetical order and prints:

- Algorithm and approach chosen by the model
- Time and space complexity
- Generated Python code
- Test case results (PASSED / FAILED)
- If any test fails: a self-correction attempt with the fixed code

### Problem JSON format

Each problem in `/problems/` must follow this structure:

```json
{
  "title": "Detect Cycle in Directed Graph",
  "description": "Given a directed graph, detect if it contains a cycle. Print YES if cycle exists, otherwise NO.",
  "test_cases": [
    {
      "input": "3 3\n1 2\n2 3\n3 1",
      "expected_output": "YES"
    },
    {
      "input": "3 2\n1 2\n2 3",
      "expected_output": "NO"
    }
  ]
}
```

---

## 🧪 Testing

### Run all tests

```bash
pytest tests/ -v
```

### Run with coverage

```bash
pip install pytest-cov
pytest tests/ --cov=agent --cov-report=html
```

### Test structure

- **`TestRunCode`** — validates code execution and stdin handling
- **`TestEvaluate`** — validates test case evaluation logic
- **`TestGetSolutionCode`** — validates solver response format (mocked API)
- **`TestGetResolution`** — validates autocorrection response format (mocked API)

Runner tests run without any API calls. Solver tests use mocks — no API cost.

---

## 🗺️ Supported Graph Problems

The agent is designed to solve problems involving:

| Algorithm | Example Problem |
|---|---|
| BFS | Shortest path, reachability |
| DFS | Cycle detection, connected components |
| Dijkstra | Weighted shortest path |
| Topological Sort | Task scheduling, dependency resolution |
| Bipartite Check | Graph 2-coloring |

---

## ⚠️ Known Limitations

### Model Dependency
The correctness of the generated solution depends entirely on the AI model. The current model is set in `agent/solver.py`:

```python
model_gemini = "gemini-2.5-flash"
```

- A more capable model (e.g. `gemini-2.5-pro`) will produce more reliable solutions.
- A weaker model may generate code that fails even after self-correction.
- The self-correction step runs **only once** — it does not loop until the solution is correct.

### API Rate Limits (Free Tier)
The Gemini free tier has strict rate limits per minute and per day. If you hit a quota error:
- Wait a few minutes and try again.
- Switch to a model with higher free quota (e.g. `gemini-2.5-flash-lite`).
- Upgrade at [aistudio.google.com](https://aistudio.google.com).

### Input Format Sensitivity
The agent instructs the model to read input using `sys.stdin.read().split()`. Some models may deviate and use `input()` or a `solve()` function instead. The runner handles both cases automatically.

---

## 📦 Dependencies

```
google-genai>=1.0.0
python-dotenv>=1.0.0
pytest==7.3.1
```

Install all:
```bash
pip install -r requirements.txt
```

---

## 🎓 Educational Context

This project demonstrates:

1. **Prompt Engineering** — Structured prompts that enforce JSON output format and code style
2. **AI Agent Design** — Input → Generate → Execute → Evaluate → Self-correct loop
3. **Software Engineering Practices** — Modular architecture, unit tests, mock-based testing
4. **Graph Algorithm Knowledge** — Problems covering BFS, DFS, Dijkstra, Topological Sort

---

## 📚 References

- **Introduction to Algorithms** (CLRS) - Cormen, Leiserson, Rivest, Stein
- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Google AI Studio](https://aistudio.google.com)

---

## 📧 Contact

**Geronimo Martinez Nuñez**
Systems Engineering Student
Escuela Colombiana de Ingeniería Julio Garavito

- GitHub: [@MimiRandomS](https://github.com/MimiRandomS)
- LinkedIn: [geronimo-martinez-nunez](https://www.linkedin.com/in/geronimo-martinez-nunez/)

---

## 📄 License

This project is for educational purposes as part of the ALDA course curriculum.

---

## 🙏 Acknowledgments

- Professor **Nicolas Quevedo** - Algorithm Analysis and Design (ALDA)
- Escuela Colombiana de Ingeniería Julio Garavito

---

**⭐ If you found this helpful, please star the repository!**
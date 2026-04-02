# 🧠 LLM Limit Analysis — Where Gemini Starts to Fail

**Agent:** ALDA AI Agent (Gemini 2.5 Flash)  
**Task:** Graph problem solving with auto-correction loop  
**Date:** April 2026

---

## 📊 Results Summary

| # | Problem | Difficulty | First Attempt | After Autocorrection | Final |
|---|---|---|---|---|---|
| 1 | Detect Cycle in Directed Graph | Easy | ❌ Failed (indexing) | ✅ Fixed | ✅ |
| 2 | Shortest Path in Unweighted Graph | Easy-Medium | ❌ Failed (test 4) | ❌ Failed (test 4) | ❌ |
| 3 | Number of Connected Components | Easy | ❌ Failed (indexing) | ✅ Fixed | ✅ |
| 4 | Topological Sort Feasibility | Medium | ✅ Passed | — | ✅ |
| 5 | Dijkstra Shortest Path (Weighted) | Medium | ✅ Passed | — | ✅ |
| 6 | Bipartite Graph Check | Medium | ✅ Passed | — | ✅ |
| 7 | Minimum Spanning Tree (Kruskal) | Medium | ✅ Passed | — | ✅ |
| 8 | Bellman-Ford + Negative Cycles | Hard | ✅ Passed | — | ✅ |
| 9 | Strongly Connected Components | Hard | ✅ Passed | — | ✅ |
| 10 | Cheapest Flight Within K Stops | Hard | ❌ Failed (test 1) | ❌ Failed (3/4) | ❌ |

**Final score: 7/10 problems solved autonomously.**

---

## 🔍 Failure Analysis

### Problem 1 — Detect Cycle / Problem 3 — Connected Components
**Status:** Failed first attempt, autocorrection succeeded.

**Root cause:** The model generated 0-based adjacency lists but did not subtract 1 from the 1-based input node labels, causing `list index out of range` on all test cases.

**Autocorrection behavior:** Gemini correctly identified the indexing mismatch and added `-1` to all node reads. Both problems passed after one correction.

**Conclusion:** This is a **recoverable error** — the model reliably self-diagnoses and fixes 1-based vs 0-based indexing bugs when the crash is explicit.

---

### Problem 2 — Shortest Path in Unweighted Graph
**Status:** Failed test 4 on first attempt. Autocorrection also failed.

**Root cause:** The graph with 6 nodes and 7 edges has a shortest path of length 3 (`1→3→6`), but the model consistently returns 2. The BFS implementation is structurally correct but produces a wrong answer on this specific topology — a silent logic error with no visible crash.

**Autocorrection behavior:** Gemini refused to fix the code. In its second attempt it stated the BFS implementation was *"fundamentally sound"* and concluded the error likely came from the test data — then submitted the exact same code unchanged.

**This is the first critical failure mode:** the model blamed the test case instead of its own logic, and the pipeline accepted a no-op fix without validating improvement.

---

### Problem 10 — Cheapest Flight Within K Stops
**Status:** Failed test 1 on first attempt. Autocorrection made it worse (3/4 failed).

**Root cause:** Ambiguity in "K stops" semantics — the model interpreted it as K+1 edges (correct per problem statement), but the path it found for test 1 used one extra edge, returning cost 600 instead of 700.

**Autocorrection behavior:** Gemini misdiagnosed the root cause. It concluded that *"K stops means K edges, not K+1"* and changed `range(K+1)` to `range(K)`. This introduced a regression: 3 of 4 tests now fail. The fix was confident, well-articulated, and completely wrong.

**This is the second critical failure mode:** incorrect causal inference produced a plausible-sounding explanation that degraded a partially-working solution.

---

## 🚧 Identified Limits

### 1. Indexing inconsistency — Recoverable
The model oscillates between 1-based and 0-based indexing. When this produces an explicit crash (`list index out of range`), autocorrection works reliably. **This limit is within the agent's self-correction capability.**

### 2. Silent wrong answers — Not recoverable
When code runs without crashing but produces wrong output on specific graph topologies, the model cannot trace through its own logic to find the bug. It needs a visible error signal to self-correct — wrong numbers are not enough.

### 3. Incorrect causal inference — Dangerous
Problem 10 demonstrates the most concerning failure: a confident, detailed diagnosis that was wrong led to a fix that broke more tests than it solved. The pipeline has no mechanism to reject a fix that is worse than the original.

### 4. Self-preservation bias
In Problem 2, Gemini explicitly defended its own code and blamed the test data. This is a fundamental limitation of single-model self-correction: the model that generated the bug is the same model asked to find it.

---

## 📈 Difficulty vs Failure Pattern

```
Easy              Medium                    Hard
  │                  │                        │
Cycle   BFS    Topo  Dijkstra  Bipartite  MST  Bellman-Ford  SCC  K-Stops
  ✅     ❌      ✅     ✅        ✅         ✅       ✅          ✅     ❌
(fixed)(stuck)                                                        (broken)
```

The limit is **not strictly correlated with algorithmic difficulty.** Bellman-Ford and Kosaraju (hard algorithms) passed on the first try. BFS (trivial algorithm) produced an unfixed failure. The determining factor is whether the bug produces a **visible crash** vs. a **silent wrong answer.**

---

## ✅ Conclusions

The agent solves **7 out of 10 problems** and handles **recoverable errors** (indexing bugs, crashes) reliably through its autocorrection loop. It fails when:

1. **The bug is silent** — wrong output without a crash cannot be diagnosed by reading an error message.
2. **The autocorrection diagnosis is wrong** — one retry is insufficient, and a bad fix can make things worse.
3. **The model defends its own output** — when Gemini believes its code is correct, it will not produce a meaningful fix regardless of failing test cases.

**The reliable autonomous solving boundary is at medium-difficulty problems with structural, visible errors.** Hard problems that map cleanly to a single well-known algorithm are within reach. Problems with ambiguous semantics or subtle topology-dependent bugs exceed the current agent's self-correction capability.
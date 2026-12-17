# CPP vs PYTHON IMPROVER-SWAP IMPLEMENTATION COMPARISON (Mission 2)

**Project Genesis V4 · 17 December 2026**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

Two materially different implementations of the improver-swap idea exist. They are **not** independent
replications of each other: a second implementation in another language is not automatically an
independent scientific replication. This file states what each establishes and what it cannot.

## 1. What each implementation is

| | **Python (real inventor)** | **C++ (abstract numeric-policy domain)** |
|---|---|---|
| Location | `improver-swap-test-20261217/` | `genesis-v3-20261217/exp1_swap/` |
| Parent P0 | frozen INF-1 inventor + frozen V0 micro-IR | hand-built 22-number numeric policy `prog({{ANY},{TWEAK1},{EVAL}})` |
| Improvement state I1 | learned prior P1 (feature counts, reorders enumeration) | `HAND()` — a hand-designed richer policy (rank/cross/move/tweakk/eval/drop/keep/recheck/adapt) |
| Task domain | real held-out functions (window/order/latch) over the micro-IR | synthetic program-search worlds (bits/lists/nums) + SAT + scheduling |
| Evaluator | fail-closed gate `ops.evaluate` + dual scorers | internal `heldout()` in the C++ simulator |
| Causal control | SHUFFLE (permuted prior), COMPUTE (I0 + Δ) | C (I0 at 2M budget), R0 (no improvement) |

## 2. Hypotheses compared

- **Python:** does a *learned* search prior (state learned by the improver itself) produce better
  successors than the un-improved improver, matched budget, same frozen parent?
- **C++:** does a *different improvement algorithm* (HAND vs I0) produce better successors from the
  same frozen parent, matched meta-budget, common random numbers?

These test different things: the Python experiment tests a learned *state*; the C++ experiment tests a
*different algorithm*. Neither tests improver-edits-improver (that is Experiment Five).

## 3. Failure modes (both, honestly reported)

- **C++ toy: BLOCKED.** The frozen parent P0 has zero solver gain, so the meta objective is flat at its
  origin — neither I0 nor HAND can climb it (episode(P0, dev) = 0.0 on all sampled worlds). A
  solver-level gradient exists (I0 > P0, HAND ≥ I0) but the meta layer cannot exploit it. Root cause:
  single-episode-per-eval meta objective, high variance, zero-gain start point.
- **Python: reach is budget-limited.** At 60k ops/task, most held-out tasks are "budget" (unsolved);
  the prior's effect appears as a *reach* and *cost* shift, not a large solve-rate jump.

## 4. What each establishes

- **Python** establishes (pending the full 960-cell run) whether the learned prior *causally* improves
  the real inventor under matched compute — D1/D2/D3/E on real held-out functions. This is the
  canonical Experiment One.
- **C++** establishes a *negative about the toy substrate*: the numeric-policy meta layer has no
  headroom, so it cannot decide the causal question. It is a controlled negative, not a replication.

## 5. Discrepancies

The two do not disagree on a shared result — they are built on different substrates. The C++ substrate
was written to be cheap; its degeneracy is itself the finding. The Python substrate is the real
inventor; its result is pending.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

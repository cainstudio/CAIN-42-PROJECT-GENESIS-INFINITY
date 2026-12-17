# Mission 2 — C++ abstract simulation vs real micro-IR swap test (17 Dec 2026)

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

Two *different* swap experiments exist. They are not independent replications of each other.

## 1. The two implementations

| | Real inventor swap test | C++ abstract simulation |
|---|---|---|
| Path | `cain-work/improver-swap-test-20261217/` | `cain-work/genesis-v3-20261217/exp1_swap/` |
| Substrate | frozen CAIN V0 micro-IR program search (`cain.meta_v3`, `cain.ksr81r`) | 22-number numeric policy over 18 ops (`improver2/v2` headers) |
| Improver | `inventor.invent` + learned prior (feature counts that reorder enumeration) | `improve()` numeric search policy |
| Parent | frozen inventor + frozen V0 search space | weak improver `prog({ANY,TWEAK1,EVAL},cap2)` |
| Held-out | 12 INF-1 functions, function-level contamination-checked | SAT (d3) + scheduling (d4) toy worlds |
| Arms | I0, I1(prior P1), SHUFFLE, COMPUTE(Δ ops) | A=I0(M), B=HAND(M), C=I0(2M), R0=parent |
| Budget | 60,000 ops/task (micro-IR ops) | meta episodes × inner practice trials |

## 2. What each establishes (and cannot)

**Real swap test.** The improver's *algorithm* is frozen by design; the only generational change is a learned prior that reorders enumeration. Its question is narrow and precise: *does the learned state, at matched budget, cause a better successor, and is that gain content-driven (D2) and not merely compute (D3)?* It **cannot** test "improver-edits-improver" (that is Experiment Five) — its own §6 says so. It is the Experiment One V4 refers to.

**C++ abstract simulation.** A deliberately abstracted numeric improver whose improvement mechanism (search policy) is itself the search object. Its question was meant to be the swap test at the *algorithm* level (does a richer improvement algorithm beat a simple one). It found — and I report — that at the chosen parent the meta objective is **degenerate** (parent gain = 0.0 everywhere), so neither algorithm can climb; the result is a null driven by a flat landscape, not by equality of the algorithms.

## 3. Why they are NOT independent replications

- Different hypothesis: the real test asks about learned *state*; the C++ one asked about improvement *algorithm*.
- Different substrate and evaluator (micro-IR gate vs toy world held-out).
- Different failure mode: the real test has a real search space with a measured gradient (INF-1 reported 9–27× ops savings); the C++ one has no meta gradient at its chosen parent.

A claim of "independent replication" would require the *same* hypothesis, *same* tasks, *same* evaluator, re-implemented. Neither is that. Both are labeled accordingly.

## 4. What the C++ null actually contributes

It localizes a general risk that also constrains the real experiment: **a swap test is only decisive if the parent sits on a non-degenerate gradient.** The C++ diagnostic (`DIAGNOSTIC_SIGNAL.txt`) is a cheap, reproducible way to check that before spending a real run. This is a methodological guard the program should adopt for every future swap test (the "headroom check" the bottleneck map already calls for).

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

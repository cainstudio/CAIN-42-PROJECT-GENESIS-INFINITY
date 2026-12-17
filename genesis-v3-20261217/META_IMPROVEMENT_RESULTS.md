# META-IMPROVEMENT (improver-improves-improver) — RESULTS — 17 Dec 2026

**Status:** `RUN · COMPLETED · NEGATIVE · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## Question (preregistered in `exp1_swap/meta_climb.cpp`)

Does a variance-reduced self-modifying meta-improver produce a successor that beats its frozen parent (I0) on protected tasks, under matched resources and common random numbers?

## Method

- Parent = `I0()` (non-degenerate; measured +11pp dev / +58pp protected).
- Meta-improver = hill-climb, selecting on variance-reduced dev meta-eval (K=12 worlds), 30 steps, mutate 1–3 policy dims.
- Arms measured on the SAME protected worlds (common random numbers): meta-successor, random-search control (same eval budget), parent with 2× solver budget, and the parent itself.
- N=6 seeds; two-way bootstrap 95% CI + sign test.

## Results (paired deltas on protected domains)

| Contrast | mean pp | 95% CI | p_sign | verdict |
|---|---|---|---|---|
| meta-successor − parent | −0.136 | [−1.80, +1.01] | 0.938 | **null** |
| random-successor − parent | 0.000 | [0.00, 0.00] | 1.000 | null (no-op) |
| parent(2× solver budget) − parent | **+1.229** | [+0.76, +1.78] | 0.031 | **significant** |

Protected-regression share: meta 2/6, random 0/6.

## Interpretation (fail-closed)

1. **The self-modifying improver did not improve itself.** Its successor is statistically indistinguishable from (slightly worse than) the frozen parent, and it regressed on 2 of 6 seeds.
2. **The only reliable gain came from more compute, not better machinery.** Giving the original improver 2× solver budget yields +1.2pp — precisely the confound the mission warns against ("do not confuse additional compute with intelligence growth").
3. **The random-modification control is a no-op**, so the meta-search also failed to find any single-dimension tweak that helps at this granularity. The improver representation (22 numbers, 18 ops) has too little exploitable structure for self-modification to matter at these budgets.

## What this does and does not establish

- It **rejects** improver-improves-improver *in this toy numeric-policy substrate* at these budgets. Level 1 is **not established** here.
- It does **not** bear on the real micro-IR inventor swap test, which is a different substrate with a different (verified) search space and is running separately.
- The meta-improver spent ~360k practice trials per successor to produce ≈0 gain, while a cheaper compute bump produced the only gain — a concrete break-even negative.

## Reproduce

```bash
cd exp1_swap && g++ -O2 -std=c++17 -o meta_climb meta_climb.cpp
./meta_climb 6 12 40 1000 30   # ~4 min
```

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

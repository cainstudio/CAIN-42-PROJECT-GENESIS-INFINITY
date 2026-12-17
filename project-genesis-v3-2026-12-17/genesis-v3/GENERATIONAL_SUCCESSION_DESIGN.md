# GENERATIONAL SUCCESSION DESIGN (Mission 7)

**Project Genesis V4 · 17 December 2026**
**Status: DESIGN (infrastructure; no generation beyond G1 is claimed).**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

This defines the immutable artifacts and rules for a controlled generational ladder G0→G7. It does
**not** claim G2–G7 evolution; it defines what evidence a generation must carry to count.

## 1. Immutable artifacts per generation

Every generation records, hash-pinned:

- **Parent artifact** (the improver/inventor it starts from).
- **Child artifact** (what it produced).
- **Improvement algorithm** (the learning/editing rule used).
- **Inherited knowledge** (prior, library, registry).
- **Compute expenditure** (ops per phase, by cost category).
- **Experiment history** (seeds, arms, budgets).
- **Evaluation results** (raw rows + scorer output).
- **Verification records** (independent scorer verdict + hashes).

## 2. Generations

| Gen | Meaning | Produced how | Gate |
|---|---|---|---|
| G0 | frozen original improver/inventor | human-written (recorded) | baseline |
| G1 | improved improver (learned prior P1) | G0's learning round | Level 1 causal test (swap) |
| G2 | successor produced by G1 | G1's learning round | frozen-parent swap vs G1 |
| G3–G7 | subsequent generations | each by its predecessor | swap test each step |

## 3. Rules

- Every generation: frozen-parent swap test wherever possible (same parent handed to the incumbent
  and the candidate improver, matched budget, many seeds).
- Matched-budget controls mandatory.
- Separate the **intelligence axis** (solves more tasks) from the **improver axis** (produces better
  successors). A generation that solves better but does not *improve better* is not a stronger improver.
- Failed generations remain in the record (no pruning).
- Each generation carries a full cost + performance profile (see Experiment Four).

## 4. What is NOT claimed

- No compounding from a single successful generation.
- No G2–G7 result until each step passes its own swap test.
- No lineage-drift comparison dressed up as causal evidence.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

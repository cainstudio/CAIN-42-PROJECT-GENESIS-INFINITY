# REACHABILITY GAP ANALYSIS — 17 Dec 2026

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

The repaired toy substrate showed a real improvement gradient (parent I0 → HAND ≈ +9pp dev / +3.6pp protected), but the meta-improvers could not reach it. This document distinguishes *why*, against the four failure modes the mission names. All measurements are from `exp1_swap/` (headroom, meta_climb, coordinated).

## The four failure modes — verdicts

| Mode | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| **A. Objective noise** | meta-eval too noisy to rank improvers | **CONFIRMED (contributing)** | At protected eval with ≤20 worlds, HAND is indistinguishable from I0 (e.g. `coordinated` seed 1: HAND−parent = −6.8pp; the +3.6pp protected gap is smaller than eval noise at low K). |
| **B. Local operator limitation** | better improver needs coordinated multi-slot changes | **CONFIRMED (form of D)** | HAND differs from I0 at 6+ slots, the cap, and caution; single-point gaussian mutation cannot make that jump. |
| **C. Representation limitation** | space cannot express the better improver | **REJECTED** | HAND *is* a point in the same 22-number / 18-op space. The space can express it; the search cannot find it. |
| **D. Search and budget limitation** | expressible but not reachable within budget | **CONFIRMED (dominant)** | Local hill-climb (meta_climb): null (−0.14pp). Population/crossover search (coordinated): no improvement at feasible budgets. Compute control beats both (+1.2pp, p=0.03). |

## Diagnosis

The reachability gap is **A + D (with B as its concrete form), not C**. The better improver is *expressible* (HAND is in the search space) but *not autonomously reachable*: the meta-objective is too noisy for the current search operators to detect the gradient, and the coordinated changes HAND requires are not found by the searches available at feasible compute. There is no evidence that any *autonomous* mechanism, as opposed to the human who wrote HAND, can close this gap.

## What this means

1. The toy numeric-policy substrate is **adequately characterized and not a viable path to a Level-1 result**: its improver-quality differences (~3.6pp protected) are comparable to protected-eval noise, so any improver-improvement signal is at the edge of measurability.
2. **The load-bearing result for Level 1 is the real micro-IR inventor swap test** (running separately), whose substrate has a verified search space and (per INF-1) a 9–27× ops-saving gradient, not the toy C++ substrate.
3. The honest open question is **not** "is the objective flat" (no) nor "is the space expressive" (yes) but "can any autonomous search algorithm, as opposed to more compute or a human design, discover the coordinated change that reaches the better improver" — and that remains **unresolved**.

## Distinction preserved

Knowing that a superior candidate exists (HAND) is **not** the same as autonomously discovering how to construct it. HAND was used only as a positive-control diagnostic; it was never supplied to the meta-improvers as an input, and no meta-improver reproduced it.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

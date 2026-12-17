# Toy swap re-run after substrate repair — second bottleneck found · 17 Dec 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## What was done

`swap_test_v2.cpp` re-runs the toy improver swap test with two fixes over the frozen `swap_test.cpp`:
1. frozen parent re-parented from the flat `P0` onto `P_rank` (non-degenerate, `headroom_diag` shows episode
   mean +0.13–0.22 on practice domains, spread 0.36–0.61);
2. variance-reduced meta-eval (`Meta2`: each practice trial = mean of K episodes).

## Result (smoke, W=2 seeds, M=20, K=2)

```
SA == SB == SC == SR  (all arms return the parent unchanged)
B-A = 0.0000   C-A = 0.0000   A-R0 = 0.0000   B-R0 = 0.0000
```

## What this means (honest)

Re-parenting fixed the **flat-origin** defect but exposed a **second bottleneck**: the repaired parent is at
(or near) a **local optimum of the meta objective**, so the meta-improvers' local operators (`TWEAK1`/`TWEAKK`,
`RANK`, `CROSS`, …) cannot move it to a better improver — even though a better improver (`HAND`) exists
elsewhere in the space (headroom_diag: HAND beats P_rank on practice d0 by +0.10). This is a **reachability
gap**, not a flat objective: it mirrors the real micro-IR bottleneck A in `GENESIS_BASELINE_001`
("expressible but not reachable within budget").

Two candidate causes (not yet separated): (a) high meta-objective noise (sd ≈ mean) swamps the ~+0.10
practice-domain headroom; (b) the meta-improver's local operators cannot make the coordinated multi-dimension
change needed to reach a better improver program. The discriminating probe (K=12) did not finish within 110 s:
the toy's meta-improvement is compute-expensive (each meta trial = a full inner `improve` run).

## Conclusion for the toy

Re-parenting is **necessary but not sufficient**. The toy needs either (i) a parent with larger, less-noisy
practice-domain headroom, (ii) a meta-improver with operators capable of coordinated modification, and/or
(iii) much cheaper/parallel meta-evaluation. This is a substrate-design problem, not a CAIN capability claim.

**This is a synthetic methodology harness. It says nothing about the real micro-IR improver, which is measured
by Experiment One (`improver-swap-test-20261217`), still running separately.**

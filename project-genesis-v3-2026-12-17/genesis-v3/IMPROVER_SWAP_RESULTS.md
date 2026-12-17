# EXPERIMENT 1 — IMPROVER SWAP TEST — RESULTS (17 Dec 2026)

**Status:** `IMPLEMENTED · RUN (diagnostic decisive) · FULL RUN BLOCKED BY SUBSTRATE · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## Preregistration (frozen before interpretation)

- **Parent P0** = frozen weak improver `prog({{ANY,0.2},{TWEAK1,0.3},{EVAL,0.3}}, cap 2, caution 0)`. Identical for all arms.
- **I0** = original improvement algorithm = `improve` driven by `I0()` (best/tweak1/eval/replace, cap 2).
- **I1** = improved improvement algorithm = `improve` driven by `HAND()` (rank/cross/move/tweakk/eval/drop/eval/keep/recheck/adapt, cap 10, caution 0.8).
- **Arms:** A = I0(M), B = I1(M), C = I0(2M) compute control, R0 = parent unchanged.
- **Matched:** same parent, same op library (18 ops), same task distribution (domains 0/1 for meta), same meta budget M, same meta seed stream (common random numbers).
- **Protected eval:** fresh worlds on domains 3 (SAT) and 4 (scheduling), never seen during meta improvement.
- **Decision rule:** B−A protected gain > 0 with one-sided 95% CI low > 0 and sign test p < 0.05; zero protected regressions.

## Result

The full run at W=12, M=200, B_inner=2000 did **not complete within the wall-clock budget** (HAND's `eval` operators multiply the meta cost ~10×; the engine is not optimized for these budgets). A **signal diagnostic** (`exp1_swap/DIAGNOSTIC_SIGNAL.txt`) was run instead and is decisive:

```
direct solver gain (mean over 40 worlds, B=2000):
  P0   d0=+0.0000  d1=+0.0000  d2=+0.0000  d3=+0.0000  d4=+0.0000
  I0   d0=+0.1318  d1=+0.0992  d2=+0.1137  d3=+0.4628  d4=+0.6725
  HAND d0=+0.2345  d1=+0.2069  d2=+0.2241  d3=+0.5453  d4=+0.6741

meta: improve(I0, Meta(P0), M=50/200/500)  -> P0 unchanged (no-op)
meta: improve(HAND, Meta(P0), M=200/500)   -> adds rank(0.33) only (no measurable gain)

episode(P0, dev_world) = 0.0 on all 20 sampled dev worlds  (flat, degenerate meta landscape)
```

## Interpretation (fail-closed)

1. **A gradient P0 → I0 → HAND exists** (I0 beats P0 by +0.10–0.67pp; HAND beats I0 by +0.01–0.10pp on 4 of 5 domains). So the *solver* improver is not fully saturated.
2. **But the meta layer cannot exploit that gradient.** Both I0 and I1 fail to turn the frozen parent P0 into a successor measurably better than P0. The meta objective `episode(parent, dev)` is exactly 0.0 at the start point, so the search has a flat landscape and no direction.
3. **The swap test is therefore not decisive here** — not because I1 ≈ I0, but because *neither* improvement algorithm has a non-degenerate objective to optimize. Any B−A comparison would be comparing two near-identical no-op successors, which is what IMPROVER-2 already observed (products "identical to I0").

## Blocker (precise, reproducible)

**The improver substrate has no meta-level headroom.** Specifically:
- The parent is chosen with zero solver gain, so the meta objective is flat at its origin.
- The meta objective uses one solver episode per evaluation with high variance, so even a non-degenerate start point would give a weak gradient.
- The improver representation (22 numbers, 18 ops) may be too coarse for the meta search to make fine improvements.

## What is NOT claimed

- No causal improver improvement (Level 1) is established.
- No evaluator-fidelity, no-regression, or break-even conclusion beyond the computed `swap_test.cpp` columns (regression share, meta cost) that were never produced because the full run did not finish.
- The diagnostic is a **single-session, single-machine** measurement; it is not an external replication.

## Next step

Fix the substrate before re-running E1: (a) start the meta from a parent with non-zero gradient (e.g., a solver-improvement family where HAND reliably beats I0), (b) variance-reduce the meta-eval by averaging K episodes under common random numbers, (c) re-time the engine or lower B_inner so the full W-seed run completes. This is a well-defined engineering task, not a new research question.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

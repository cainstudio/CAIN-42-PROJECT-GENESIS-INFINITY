# Substrate failure analysis — C++ toy improver (GENESIS V4 Mission 1)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Internal study. Headers reused unchanged from `genesis-v3-20261217/exp1_swap/` (toy improver, numeric-policy domain).

## Confirmed cause (code + measurement)

The frozen parent `P0 = prog({ANY 0.2, TWEAK1 0.3, EVAL 0.3}, keep 2, caution 0)` has **exactly zero**
episode on every world:

```
episode(P0) mean=+0.0000  sd=0.0000  min=max=+0.0000  spread=0.0000   (domains 0,1,2,3,4)
```

`episode(g)` (`meta.h:9`) is the held-out solver gain the improver produces on a fresh world. Because it is
identically 0 at the origin, the meta objective that the swap test optimizes is **flat with zero gradient** —
so both the original (`I0`) and improved (`HAND`) meta-improvers collapse to a no-op successor (confirmed in
`DIAGNOSTIC_SIGNAL.txt`: `improve(I0, Meta(P0)) -> P0 unchanged`, `improve(HAND, Meta(P0)) -> adds rank only`).

Mechanism (code): P0's operators are `ANY` (pick a random artifact), single-dimension `TWEAK1`, and `EVAL`,
with `keep=2` and no `BEST`/`REPLACE` (`core.h:30-57`). These cannot move the solver policy toward the true
distribution within the budget, so they register zero gain. `I0` and `HAND`, which add `BEST`/`REPLACE` (or
`RANK`/`KEEP`/`ADAPT`), demonstrably gain `+0.09`–`+0.67` (see `headroom_diag_output.txt`).

## Confirmed vs hypothesis

- **Confirmed:** flat meta landscape at the origin; P0 zero-gain + zero-variance; meta-improvers produce no-op
  successors. This is a **harness/substrate construction defect** (a degenerate parent), not a property of
  CAIN's real micro-IR inventor, which Experiment One is measuring separately.
- **Hypothesis (plausible, not yet isolated):** `IMPROVER_SWAP_RESULTS.md` also lists (a) single-episode
  meta-eval variance and (b) 22-number/18-op representation coarseness as contributing causes. The
  zero-variance parent is sufficient to explain the null; these two have not been shown necessary.

## What this does NOT mean

- It does not show the real micro-IR improver has no headroom. That is Experiment One (still running).
- It does not show meta-improvement is impossible in this toy. The diagnostic shows the *solver-level*
  improvers (I0, HAND) already gain, so a re-parented meta objective is non-degenerate (next file).

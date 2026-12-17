# SWAP TEST — FAILURES AND LIMITATIONS (17 Dec 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Failed preregistered rules

- **D1 (improvement)** — FAIL: I1 − I0 = +0.0864, below the 1/11 threshold; 95% CI low = 0.0.
- **D2 (content matters)** — FAIL: I1 − SHUFFLE = 0.0 exactly.
- **D3 (causal vs compute)** — FAIL: same as D1; COMPUTE does not differ from I0.

## What the negative means (and does not mean)

The learned prior P1 does **not** causally improve the improver's reach on held-out tasks beyond a
single-task, content-independent reordering effect. This is a **negative** for the "improved improver
reaches more" claim, and it is consistent with the INF-1 PLAN §9 power note. It is *not* evidence that
recursive self-improvement is impossible — only that *this* improver state (a feature-count prior over a
fixed enumeration) does not constitute a measured improvement of the improvement machinery.

## Limitations

1. **Development seeds, not the frozen INF-1 seed set.** These are seeds 580001–580020, preregistered
   as a *pilot*. The frozen INF-1 held-out run (drand round 6736165) is separate and still the
   definitive held-out measurement.
2. **Budget-bound reach.** At B = 60,000 ops/task, most held-out tasks are budget-exhausted; the prior
   cannot extend reach within B except on one task.
3. **The improver's algorithm is unchanged across arms by design.** This test measures the causal
   effect of the learned *state*, not "improver-edits-improver" (Experiment Five). A null here does not
   rule out an improver that *edits its own algorithm*.
4. **Single task drives the result.** The only cross-arm solve difference is `inf_h12_latch_longest`.
   The conclusion is correspondingly narrow.

## Preserved negatives

All 960 raw rows, the D1/D2/D3 failures, and the SHUFFLE≡I1 equivalence are preserved in
`results/heldout.jsonl` and this file. No task was removed, no threshold was changed post-hoc.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

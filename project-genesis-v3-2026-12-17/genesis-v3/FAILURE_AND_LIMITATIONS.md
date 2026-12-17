# FAILURE AND LIMITATIONS

**Project Genesis V3 · 17 December 2026**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

Negative findings are preserved, not hidden. This is the running ledger.

## Confirmed limitations and negatives

1. **C++ toy swap substrate (self-contained numeric-policy domain) — BLOCKED.** The frozen parent P0
   has zero solver gain, so the meta objective `episode(parent, dev)` is exactly 0.0 at its origin:
   a flat landscape with no gradient. Neither the original (`I0`) nor the improved (`HAND`) algorithm
   can turn P0 into a measurably better successor. A solver-level gradient exists (I0 beats P0 by
   +0.10–0.67pp; HAND beats I0 by +0.01–0.10pp on 4/5 domains) but the meta layer cannot exploit it.
   Root cause: single-episode-per-eval meta objective with high variance + a zero-gain start point.
   This localizes and explains IMPROVER-2's earlier null.
   (See `IMPROVER_SWAP_RESULTS.md` in this directory; the C++ toy is `exp1_swap/`.)

2. **INF-1 curriculum reach is limited.** G0 solved 5/13 curriculum tasks within 60k ops; the
   prior reorders search and may not extend reach (INF-1 PLAN §9). The held-out set is therefore
   expected to be largely "budget-exhausted" at 60k ops, which bounds the Experiment One effect size.

3. **First-round dominance.** The RSI meta-analysis (2612.14864) finds gains are first-round,
   increments shrink, no compounding, and few studies use compute-matched controls. CAIN has not
   demonstrated compounding; its own IMPROVER-2 result was null with a measured cause.

4. **Selection targets the wrong objective.** Selection on solver-improvement correlates only +0.3
   with improver-improvement (BOTTLENECK §F). Descendant scoring (HGM CMP) is not yet implemented.

5. **OOD transfer is not separated from in-family reach.** AI4AI-Bench and the CAIN baseline both
   show gains concentrating in-distribution.

## What is NOT claimed

- No causal improver improvement (Level 1) is established yet.
- No evaluator-integrity, no-regression, or break-even result beyond protocol.
- No improver invention (Level 4), recursive succession (Level 5), generational transfer (Level 6).
- Independent external replication count: **0**.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

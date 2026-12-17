# SUBSTRATE FAILURE ANALYSIS — the zero-headroom result, corrected (17 Dec 2026)

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## Confirmed causes (measured) vs hypotheses

| Claim | Status | Evidence |
|---|---|---|
| The frozen parent P0 has 0.0 solver gain on every domain | **CONFIRMED** | `exp1_swap/DIAGNOSTIC_SIGNAL.txt`: P0 = 0.000 on d0–d4 (40 worlds each) |
| The meta-eval at K=1 episode is too noisy to reveal the improver gradient | **CONFIRMED** | single-episode gain is 0 or ~0.2 with high variance; the earlier swap test collapsed to no-op |
| The whole substrate has "no headroom" | **FALSE (corrected)** | `exp1_swap/HEADROOM_RESULTS.txt`: with K=32-world variance reduction, I0 = +10.9pp dev / +57.6pp prot, HAND = +19.2pp dev / +61.2pp prot |
| P0 (ANY/TWEAK1/EVAL, cap 2) is degenerate — it is a non-functional improver, not a "weak but real" one | **CONFIRMED** | P0 produces no held-out improvement on any of 5 domains |

## The actual cause, stated precisely

The earlier "no meta-level headroom" conclusion was **about the specific parent P0, not the substrate**. P0 is a non-functional improver (0.0 gain everywhere), so the meta objective `episode(P0, world)` is a flat zero at its origin, and neither improvement algorithm could climb a flat landscape. The *substrate* (the improver representation + the solver domains) does contain a real, measurable gradient — it was invisible at K=1 episode of noise and was masked by choosing a degenerate parent.

## What the repair must do (and did)

1. **Choose a non-degenerate parent** (a real improver with non-zero gain — e.g. I0 itself, or a mid-quality policy), not a degenerate one.
2. **Variance-reduce the meta-eval**: score each candidate improver by its mean episode gain over K ≥ 32 dev worlds with common random numbers. This turned an invisible gradient into a clean, rankable one (P0 < I0 < HAND).
3. **Measure the gradient before the experiment** (headroom readiness), instead of assuming it exists.

## Remaining open item (not yet resolved)

The variance-reduced hill-climb's parent-vs-successor comparison in `HEADROOM_RESULTS.txt` is **confounded by seed** (parent and successor were re-measured on different world sets, so the ±4.1pp dev / +2.7pp prot "delta" is not interpretable). The gradient is confirmed; a clean meta-climb test must measure parent and successor on the *same* protected worlds (common random numbers) — this is the next concrete step and is already spec'd.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

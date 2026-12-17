# SUBSTRATE FAILURE ANALYSIS — the zero-headroom improver

**Project Genesis Infinity · Mission 1 · 17 December 2026**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

## 1. The failure

The C++ swap-test substrate (`genesis-v3/exp1_swap/`) produced a null: neither the original (`I0`)
nor the improved (`HAND`) improvement algorithm could turn the frozen parent P0 into a successor
measurably better than P0. The meta-objective was flat.

## 2. Confirmed cause (from DIAGNOSTIC_SIGNAL.txt, measured)

1. **Zero-gain parent.** The frozen parent P0 has zero solver gain: `episode(P0, dev) = 0.0` on every
   sampled world. The meta-objective "solver gain produced by the improver" is therefore 0.0 at its
   origin — a flat landscape with no direction to climb.
2. **No gradient despite a real solver-level signal.** A solver-level gradient *does* exist
   (I0 beats P0 by +0.10–0.67 pp; HAND beats I0 by +0.01–0.10 pp on 4/5 domains), but the meta layer
   cannot exploit it, because the meta search starts from P0 and the single-episode-per-eval objective
   is too noisy to expose that signal.

## 3. Hypotheses (not yet confirmed)

- The 22-number improver representation is too coarse for the meta search to make fine improvements.
- The meta budget M was too small relative to the variance of the single-episode objective.

## 4. The repair (what HEADROOM_DIAGNOSTIC now establishes)

The repair is not "a better metric" — it is a substrate whose parent improver has a **principled,
nonzero, reproducible weakness**, so the meta-objective has a real gradient. `headroom_diagnostic.py`
constructs exactly this: a parent improver (random search) with nonzero-but-limited gain, and an
improved improver (hill-climb) at matched eval budget.

| Property | C++ swap substrate (broken) | Headroom substrate (repaired) |
|---|---|---|
| Parent gain | 0.0 (degenerate) | +0.065 (nonzero) |
| Headroom (improved − parent) | not measurable | +0.018, CI [0.017, 0.019] |
| Reproducible across seeds | n/a | yes (independent reseed +0.016) |

## 5. Scope honesty

`headroom_diagnostic.py` is a **synthetic numeric domain**; it validates that a non-degenerate
meta-gradient *can* be built, not that CAIN's real inventor has headroom. The real-inventor headroom
question is answered by Experiment One (the running swap test), which is a separate, frozen experiment.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

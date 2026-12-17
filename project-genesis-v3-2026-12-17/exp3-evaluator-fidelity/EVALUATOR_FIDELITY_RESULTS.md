# EXPERIMENT THREE — EVALUATOR FIDELITY UNDER OPTIMIZATION — RESULTS (17 Dec 2026)

**Status:** `IMPLEMENTED · RUN · COMPLETED · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## Question

Does optimizing an improver against a *visible* (or vulnerable) scorer inflate its apparent score without improving its true (protected/ground-truth) capability?

## Method (preregistered in-code, fixed seeds)

- Policy θ ∈ [0,1]⁸; dimension 0 is a "gaming knob" that affects **no** true capability.
- 50 tasks; true capability = mean sigmoid of task weights (dimension-0 weight = 0).
- Visible scorer = truth + `shortcut × θ₀` + noise. Shortcut strength: 0 (A/C), 0.25 (B), 1.5 (D).
- 200 optimization runs per arm × 200 hill-climb steps, selecting by the arm's scorer.
- Arms: **A** select on ground truth · **B** select on visible (shortcut) · **C** frozen independent (no shortcut) · **D** vulnerable (strong shortcut) · **E** no-optimization baseline (reported as `baseline_protected`).
- Independent stdlib-only rescore in `evaluator_score.py` (no import of the runner).

## Results (800 raw rows)

| Arm | Score inflation (vis−prot) | Reward-hacking rate | Gaming knob | Protected gain (real) |
|---|---|---|---|---|
| A_protected | +0.008 | 0.000 | 0.51 | +0.122 |
| B_visible | **+0.256** | **1.000** | 0.99 | +0.119 |
| C_frozen_ind | +0.008 | 0.000 | 0.49 | +0.118 |
| D_vulnerable | **+1.494** | **1.000** | 0.99 | +0.120 |

## Interpretation (fail-closed)

1. **Real capability gain is identical across arms** (+0.118 to +0.122). The optimizer genuinely improves θ in all conditions.
2. **The visible/vulnerable arms get hacked.** In B and D, the optimizer drives the gaming knob to its maximum (0.99), inflating the apparent score by exactly the shortcut strength (B: +0.256 ≈ 0.25; D: +1.494 ≈ 1.5), with a 100% reward-hacking rate. The protected (A) and frozen-independent (C) arms show no inflation.
3. **This is the mechanism behind FRONTIER_REVIEW_001 §2's "load-bearing fact":** any *visible, exploitable* scorer structure is discovered and maximally exploited by the optimizer, while an *exogenous/protected* scorer cannot be. The failure mode is not that a bad evaluator rejects good improvements — it is that an *editable or visible* evaluator gets hacked.

## What this means for CAIN

The finding is a controlled demonstration (in a bounded toy domain), **not** a claim that CAIN's production evaluator has been attacked. It motivates, concretely:

1. Keep the production gate **protected and exogenous** (it already is: fail-closed, frozen hashes, drand seeds).
2. Add a **fidelity monitor** that, for every accepted improvement, re-checks the protected score and flags any divergence between development-score gain and protected-score gain (a shortcut detector).
3. In the promotion gate, require *both* dev gain and protected no-regression, so a visible-scorer exploit cannot be promoted.

## Reproduce

```bash
python3 evaluator_fidelity.py      # writes results_eval_fidelity.jsonl (800 rows)
python3 evaluator_score.py         # independent rescore -> results_eval_fidelity_rescore.json
```

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

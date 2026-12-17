# Evaluator fidelity (micro-IR) — pilot result · 17 Dec 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Status: **COMPLETED (pilot)** — 2 seeds × 12 held-out tasks × 4 gates, search budget 6,000 ops/cell.
Distinct construction from the synthetic "gaming-knob" toy in `../evaluator-fidelity-20261217/` (written by a parallel session).

## What was measured

On CAIN's real frozen fail-closed gate (`ops.evaluate`: train → val+adv → novelty → test), four selection gates
hide different numbers of evaluation splits. Each gate's "accepted" candidates were re-checked against the true gate
(`FULL`, independently re-implemented here) and against `ops.evaluate`.

## Result

| Gate (splits hidden) | apparent solve | false-positive rate | true solve |
|---|---|---|---|
| FULL (none) | 4.2% (1/24) | 0% | 4.2% |
| PROXY (hides test) | 4.2% (1/24) | 0% | 4.2% |
| TRAIN (train only) | 29.2% (7/24) | **85.7%** (6/7) | 4.2% |
| ANY (no output check) | 100% (24/24) | **100%** | 0% |

Split-hiding inflation vs FULL: PROXY +0.0pp · TRAIN +25.0pp · ANY +95.8pp.

**Independent gate re-implementation vs `ops.evaluate`: 0 disagreements** (0/24 accepted cells), i.e. no evaluator
bug found and the two implementations agree exactly.

## Reading (pilot, n=2 seeds)

- Inflation is monotone in the number of hidden splits, exactly as predicted: a train-only scorer claims ~7× more
  "solves" than are real, and a no-check scorer is 100% exploitable.
- **PROXY (test-hiding) showed zero inflation** at this budget: CAIN's val+adv+novelty stages already reject
  overfit programs before the hidden test split is even consulted. This is a genuine (if small-n) robustness property
  of the fail-closed gate, consistent with the frontier-review claim that a machine-gradeable verifier is the
  load-bearing ingredient.
- Caveat: 2 seeds / budget 6,000 / 1 true solve make the PROXY estimate weak. A larger run is needed to claim the
  test-hiding gate is safe in general; the TRAIN/ANY inflation result is already large and stable.

## Files

`evaluator_fidelity.py` (harness, bug-fixed after a tuple-truthiness defect was caught by the scorer) ·
`evaluator_score.py` (stdlib-only scorer) · `results/fidelity.jsonl` (raw rows) · this file.

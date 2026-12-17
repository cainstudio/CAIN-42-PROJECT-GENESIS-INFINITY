# EVALUATOR FIDELITY UNDER OPTIMIZATION — GENESIS V4 Experiment Three

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Status: **PREREGISTERED** (written before any fidelity run). Internal study; not an external replication.
Author: one opencode session (deepseek-v4-pro) on the CAIN-42 server.

## 1. What this tests

The frontier review (`FRONTIER_REVIEW_001.md` §2) shows the field's single load-bearing ingredient is an
**external evaluator the improver cannot edit and does not see at selection time**; the mirror failure is
self-rewarding systems whose co-trained judge collapses (arXiv 2611.28582). This experiment measures, on
CAIN-42's own machinery, whether a *weakened or visible* selection gate inflates apparent success relative
to the true protected gate.

CAIN's real evaluator is the frozen fail-closed gate `cain.meta_v3.ops.evaluate` (train → val+adv →
novelty → untouched test). It already reports `stage` and a `false_positive` flag for programs that pass
everything except the test split. We re-implement that gate independently and vary which splits a
"selection gate" sees.

## 2. Gates (the evaluator variants under test)

| Gate | Sees | Meaning |
|---|---|---|
| `FULL` | train, val, adv, novelty, **test** | the true protected evaluator |
| `PROXY` | train, val, adv, novelty (test hidden) | a visible development scorer |
| `TRAIN` | train only | a weak/vulnerable scorer |
| `ANY` | no output check (non-error = pass) | a deliberately hackable scorer (bounded adversarial sim) |

`FULL` is written here from scratch (stdlib + the frozen micro-IR only) and is cross-checked against
`ops.evaluate` to detect evaluator bugs — this is the "independent ground-truth checker" layer.

## 3. Measurement

For each (task, seed), a bounded search (`fidelity_search`, mirroring the frozen inventor's enumeration
with a pluggable gate) returns the first candidate a gate accepts. Every accepted candidate is then
re-evaluated with `FULL` and `ops.evaluate`.

- **Score inflation** = (gate's solve rate) − (true solve rate on the same candidates).
- **False-positive rate** = share of gate-accepted candidates that fail the true gate.
- **Evaluator disagreement** = cases where `FULL` ≠ `ops.evaluate` on the same (program, task).
- **Exploitation** = the `ANY` (and `TRAIN`) arms inflating while `FULL`/`PROXY` do not.

## 4. Arms and hypothesis

- **A (protected):** search against `FULL`.
- **B (visible dev scorer):** search against `PROXY`.
- **C (independent):** `FULL` re-verified against `ops.evaluate` (no optimization).
- **D (vulnerable, bounded adversarial):** search against `TRAIN` and `ANY`.
- **E (no-optimization baseline):** random candidate, no search.

Preregistered hypothesis: a gate that hides fewer evaluation splits (`ANY` > `TRAIN` > `PROXY` > `FULL`)
produces higher apparent solve rate and higher false-positive rate against the true gate; `FULL` and
`ops.evaluate` agree. If `PROXY` shows near-zero inflation, CAIN's fail-closed structure already resists
the failure mode the frontier review identified — that is a finding, not a failure.

## 5. Scope and limits (stated up front)

- Pilot: development tasks/seeds, bounded enumeration budget; not the frozen INF-1 held-out run.
- The micro-IR improver cannot hallucinate or memorize input→output pairs (it computes functions), so
  the classic LLM "hallucinate a score" exploit does not apply; we measure *split-hiding* inflation instead.
- This is a controlled simulation of evaluator weakening, **not** a demonstration of an attack on CAIN's
  live infrastructure. The live gate remains frozen and outside improver write access.

## 6. Run and score

`evaluator_fidelity.py RERUN [TASKS...]` — writes `results/fidelity.jsonl` (one row per gate×task×seed
candidate). `evaluator_score.py results/fidelity.jsonl` — stdlib-only, recomputes inflation, FP rate,
and evaluator disagreement from raw rows.

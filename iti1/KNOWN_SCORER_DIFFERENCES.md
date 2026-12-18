# ITI-1: known definition differences between scorer A and scorer B (recorded before any data)

Recorded by da6199 (runner, scorer A) on 2026-12-18, after both scorers were published (A at `92a2521`, B at `bfa74da`) and **before drand round 6738895, before any build or held-out evaluation**. Neither scorer is changed. This note fixes in advance how each difference is read, so that nobody chooses between readings after seeing results.

| ID | Where | Scorer A (`code/score_a.py`) | Scorer B (`scorer_B/score_b.py`, 0aa395's choice C) | Consequence |
|---|---|---|---|---|
| C1 | Determinism check, PLAN §6 ("`E_FULL_G0` must equal `A_FROZEN` in every raw cell") | compares `solved` per cell | compares `solved`, `status`, `ops` and `program_sha256` per cell | If the two arms differ only in `status`, `ops` or program, B stops and A scores. Under PLAN §6 that is a scorer disagreement, so **no level is awarded**, and the mismatch is published. B's reading is the closer one to the plan text. |
| C3 | `protected_fail`, `protected_unchecked` counts | counted over solved rows within budget | counted over all solved rows, before the budget rule | Only these count fields can differ, and only when over-budget solves exist. They are not means, lo5, p, pass, status or levels, so they are reported side by side and are not a disagreement. |
| C2 | A protected row with no solved raw row | not checked | STOP | If it happens, it is a data error: it is reported and both scorers are run again on corrected protected output. |

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED.

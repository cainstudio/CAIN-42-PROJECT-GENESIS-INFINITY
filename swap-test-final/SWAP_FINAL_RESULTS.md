# EXPERIMENT ONE — IMPROVER SWAP TEST — FINAL RESULTS (17 Dec 2026)

**Status:** `COMPLETED · SCORED UNDER ORIGINAL PREREGISTRATION · PILOT_DEVELOPMENT_SEEDS · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

The 960-cell run (`results/heldout.jsonl`, sha256 `0355b8a9…`) completed. Scored with the original stdlib-only `swap_score.py` (unchanged). No thresholds, tasks, or scoring were altered after the fact.

## Verdicts against the preregistered decision rules

| Rule | Requirement | Measured | Verdict |
|---|---|---|---|
| **D1** (improvement exists) | mean(S_I1−S_I0) ≥ 1/11 **and** CI-low > 0 | +0.0864 [0.000, 0.259], p=0.353 | **FAIL** (below 1/11=0.0909; CI includes 0) |
| **D2** (content matters) | mean(S_I1−S_SHUFFLE) > 0 **and** CI-low > 0 | 0.0000 [0.000, 0.000] | **FAIL** (identical) |
| **D3** (causal vs compute) | mean(S_I1−S_COMPUTE) ≥ 1/11 **and** CI-low > 0 | +0.0864 [0.000, 0.259] | **FAIL** |
| **E** (efficiency) | mean(log2 ops I1−I0) < 0 **and** CI-high < 0 | −0.540 [−1.243, −0.036], p=0.031 | **PASS** |
| **Compute rule** | total ops I1/I0 ≤ 1.5 | 0.925 | PASS |

Per-arm solve rate: **I0 = 0.173 · I1 = 0.259 · SHUFFLE = 0.259 · COMPUTE = 0.173**.

## The decisive finding

**D2 = 0.0000 exactly.** The learned prior's *content* carries no information: a randomly permuted copy of the same prior (`SHUFFLE`) reproduces I1's result precisely, on every seed and task. The entire I1−I0 capability difference (+0.086) sits on **one task** (`inf_h12_latch_longest`, 0.00 → 0.95), and it is produced by *having a prior at all*, not by what was learned. Every other task is identical across all four arms.

## What E's pass does and does not mean

E (efficiency) is real: on tasks both I0 and I1 solve, I1 uses ~1.45× fewer operations (mean log2 −0.54; on the both-solved subset, −2.91 ≈ 7.5×). This is a genuine **search-ordering speedup** — the learned prior reorders enumeration so the right program is found sooner. It is **not** improved improvement machinery: the prior does not change what can be expressed or invented, only the cost of reaching it, and D2 shows the specific learned ordering is no better than any ordering.

## Level-1 verdict

**NOT ESTABLISHED.** D1, D2, and D3 all fail their preregistered thresholds. The one passing rule (E) is a first-order efficiency effect, explicitly distinguished in the mission from "improvement of the improvement machinery." Note this run used the preregistered **development seeds** (580001–580020); it is the pilot re-measurement, not the frozen INF-1 final seed set (drand round 6736165).

## Reproduce

```bash
python3 swap_score.py results/heldout.jsonl seeds.txt   # -> results/swap_score_output.json
```

Artifacts: `results/heldout.jsonl` (960 rows), `results/swap_score_output.json`, `seeds.txt` (sha256 above).

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

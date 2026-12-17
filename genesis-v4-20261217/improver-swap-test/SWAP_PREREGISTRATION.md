# IMPROVER SWAP TEST — GENESIS V3 Experiment One

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Status: **PREREGISTERED** (this file is the freeze record; it is written before any final-seed run).
Author: one opencode session (deepseek-v4-pro) on the CAIN-42 server. Internal study; not an external replication.

## 1. What this tests

The frontier review (`rsi-frontier-review-20261217/FRONTIER_REVIEW_001.md` §4.2) and the literature
(Chen/Zhu/Zheng 2026, arXiv 2610.27610) flag that a lineage comparison (G2−G1) compares two improvers
that have *drifted into different states*. The swap test fixes one parent and hands it to two improvers,
so any difference is caused by the improvement algorithm, not by accumulated lineage state.

In CAIN-42's frozen machinery, the improver is `inventor.invent` over the frozen V0 micro-IR, and its only
generational change is a learned `prior` (feature counts) that **reorders** enumeration — the search space,
acceptance gate, and algorithm are all frozen (`inf1/inventor.py:61-74`). So the swap test here asks:

> From the **same frozen parent** (inventor + frozen V0 search space), same held-out tasks, same budget,
> same seeds — does the improvement algorithm's learned state (I1) produce better successors than the
> un-improved improver (I0), and is that gain attributable to the *learning*, rather than to extra compute
> or to merely having *some* reordering?

## 2. Frozen inputs

- Inventor + search space: frozen repo `genesis-infinity-review-20261217/repo/inf1/inventor.py` (sha256 in the INF-1 manifest).
- Held-out tasks: `inf1/heldout_tasks.py`, sha256 `2faf061e036b5ceb8a3fe77be715ec50d70cefca70a8767df61419bfb70bfc97`.
- Prior P1: `results/lineage.json` `G1.prior`, sha256 `d2efc6a4af9eb7369f546e476103580694cc38119976dcfe73150ee964f84452`.
- Modules: `project-genesis-recursive-improver-20261217/rerun/` (`cain.ksr81r`, `cain.meta_v3`), hash-pinned by `rerun/DEPENDENCY_HASHES.txt`.

## 3. Arms (identical parent, tasks, seeds; budget B = 60,000 ops/task)

| Arm | prior | budget | meaning |
|---|---|---|---|
| `I0` | none | B | frozen original improver (no improvement machinery) |
| `I1` | P1 (learned) | B | improved improver (prior learned by I0 on the curriculum) |
| `SHUFFLE` | P1 values permuted (seed 20261217) | B | content control: same prior size, wrong content |
| `COMPUTE` | none | B + Δ | compute-matched control: I0 given extra ops equal to I1's learning cost |

Δ = round( `lineage.json` G0.learn_ops / (n_seeds × n_tasks_run) ). With 20 seeds × 12 tasks and
G0.learn_ops = 3,137,840, Δ = 13,074; COMPUTE budget = 73,074 ops/task. Computed from the hash-pinned
lineage file, not hardcoded.

## 4. Tasks and seeds

- 12 INF-1 held-out tasks. Primary = 11 (excludes `inf_h10_cross_up_p`, the KSR-81R catalog twin).
- Seeds: fixed development range 580001–580020 (this file + `seeds.txt`, written before running).
  Development only — **not** the frozen INF-1 final seed set (drand round 6736165), which is reserved.

## 5. Preregistered decision rule

Per-seed score S_arm(seed) = mean over the 11 primary tasks of `solved`. Two-way bootstrap (seeds × tasks),
10,000 resamples, RNG seed 20261217; one-sided α = 0.05; CI low = 5th percentile.

- **D1 (improvement exists):** mean(S_I1 − S_I0) ≥ 1/11 AND CI-low > 0.
- **D2 (content matters):** mean(S_I1 − S_SHUFFLE) > 0 AND CI-low > 0.
- **D3 (causal vs compute):** mean(S_I1 − S_COMPUTE) ≥ 1/11 AND CI-low > 0.
- **E (efficiency):** on cells solved by both I1 and I0, mean(log2 ops I1 − I0) < 0 AND CI-high < 0.
- **Compute rule:** total ops I1 / I0 ≤ 1.5 (the I1 prior must not cost more overall than the search it saves).

A verdict is **PREREGISTERED/PILOT** only. None of D1–D3 alone awards any Genesis gate.

## 6. Limitations (stated up front)

- Development seeds: this is a pilot re-measurement, not the frozen INF-1 held-out run.
- The improver's *algorithm* is unchanged across arms by design; this test measures the causal effect of
  the learned state and its compute cost, not "improver-edits-improver" (that is Experiment Five).
- No improver here edits its own learning rule; the "improved improver" = same rule + learned state.

## 7. Run and scoring

`swap_run.py RERUN LINEAGE_JSON seeds.txt out.jsonl 60000` — writes one JSONL row per (arm, seed, task).
`swap_score.py out.jsonl seeds.txt` — stdlib only, imports no CAIN code, recomputes all contrasts from raw rows.

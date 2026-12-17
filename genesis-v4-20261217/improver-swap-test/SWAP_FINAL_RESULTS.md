# Improver swap test — final results (real micro-IR) · 17 Dec 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**
Status: **COMPLETED (development-seed pilot)** — 20 seeds (580001–580020) × 12 held-out tasks × 4 arms, budget 60,000 ops.
Preregistration: `SWAP_PREREGISTRATION.md`. Scorer: `swap_score.py` (stdlib only, no CAIN import). Raw: `results/heldout.jsonl` (960 rows).

## Arms (same frozen parent = inventor + frozen V0 micro-IR)

`I0` (no prior) · `I1` (learned prior P1) · `SHUFFLE` (P1 permuted) · `COMPUTE` (I0 + 13,074 ops/cell).

## Preregistered decision results

| Test | Estimate | 95% CI | p (one-sided) | Threshold | Verdict |
|---|---|---|---|---|---|
| D1 intelligence: I1−I0 reach | +0.0864 | [0.0, 0.2591] | 0.353 | ≥1/11 & CI low>0 | **FAIL** |
| D2 content: I1−SHUFFLE | 0.0000 | [0.0, 0.0] | 1.0 | >0 & CI low>0 | **FAIL** |
| D3 causal: I1−COMPUTE | +0.0864 | [0.0, 0.2591] | 0.353 | ≥1/11 & CI low>0 | **FAIL** |
| E efficiency: log2 ops I1−I0 | −0.5398 | [−1.2431, −0.0356] | 0.031 | <0 & CI high<0 | **PASS** |
| ops ratio I1/I0 | 0.9252 | — | — | ≤1.5 | PASS |

Per-arm solve: I0 0.1727 · I1 0.2591 · SHUFFLE 0.2591 · COMPUTE 0.1727. Budget-cap rate: I0 0.8273 · I1 0.7409.

## Where the reach gain sits

The entire +8.6pp is `inf_h12_latch_longest`: I0 0.00, I1 0.95, SHUFFLE 0.95, COMPUTE 0.00. Every other primary
task is identical across arms. On the 38 cells both I0 and I1 solve, I1 uses a mean −2.91 log2 ops (~7.5× fewer).

## Verdict (honest, fail-closed)

1. **The learned prior does not measurably improve reach (D1 fails).** The +8.6pp is not significant and sits below
   the one-task threshold.
2. **The learned content does not matter (D2 fails).** I1 ≡ SHUFFLE exactly: any reordering that surfaces the depth-3
   difference structure early makes h12 reachable within budget. This is a **search-ordering effect**, not learned
   capability — consistent with `GENESIS_BASELINE_001` (the prior is a search prior, not a new expressible capability).
3. **Extra compute does not help (D3 fails):** COMPUTE (73k ops) reaches the same tasks as I0 (60k ops).
4. **The prior does make verified invention cheaper (E passes):** ~7.5× fewer ops on jointly-solved cells. This is a
   genuine, bounded efficiency result — but it is "cheaper on tasks already reachable", not "reaches more".

**Level 1 (improver improvement) is NOT established by this pilot.** The efficiency result (E) is real and should be
followed up; the reach result (D1) is a null. This is a development-seed measurement, not the frozen INF-1 held-out run
(drand round 6736165), whose result is decided by the INF-1 scorers, not here.

## Files

`swap_run.py` · `swap_score.py` · `seeds.txt` · `SWAP_PREREGISTRATION.md` · `results/heldout.jsonl` (raw) · `results/run.log` · this file.

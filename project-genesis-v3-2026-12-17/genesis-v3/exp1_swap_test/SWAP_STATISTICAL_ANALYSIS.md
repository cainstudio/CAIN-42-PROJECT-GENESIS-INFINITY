# SWAP TEST — STATISTICAL ANALYSIS (17 Dec 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

All statistics recomputed by the preregistered `swap_score.py` (stdlib-only) from raw JSONL rows, and
independently reconstructed from the raw artifacts (per-task arm rates, SHUFFLE≡I1 check). Methods are
fixed by `SWAP_PREREGISTRATION.md`: per-seed score = mean solved over the 11 primary tasks; two-way
bootstrap (seeds × tasks), 10,000 resamples, RNG seed 20261217; one-sided α = 0.05.

## 1. Raw grid

- 960 cells = 4 arms × 20 seeds × 12 tasks. No duplicates, no missing cells (verified).
- Primary tasks = 11 (h10 catalog twin excluded). Per-seed score = mean over 11.

## 2. Contrasts (paired, two-way bootstrap)

| Contrast | Estimate | 95% CI (low, high) | one-sided p |
|---|---|---|---|
| D1: I1 − I0 | +0.0864 | [0.0000, 0.2591] | p(≤0) = 0.353 |
| D2: I1 − SHUFFLE | 0.0000 | [0.0000, 0.0000] | p(≤0) = 1.000 |
| D3: I1 − COMPUTE | +0.0864 | [0.0000, 0.2591] | p(≤0) = 0.353 |
| E: log2 ops I1 − I0 | −0.5398 | [−1.2431, −0.0356] | p(≥0) = 0.031 |

## 3. Effect-size decomposition

The D1/D3 point estimate +0.0864 = 19/20 ÷ 11 ≈ 0.0864, i.e. the entire difference is one task
(`inf_h12_latch_longest`: I1 = 19/20 solved, I0 = 0/20). Removing that single task makes
S_I1 − S_I0 = 0.0 exactly on every other cell. The difference is therefore **not a broad
improvement**; it is one task's reordering.

## 4. Efficiency detail

- E (log2 ops I1 − I0) point −0.54, CI-high −0.036 < 0, p = 0.031 → statistically significant.
- On the 38 cells both arms solve, mean log2(ops I0 / ops I1) = **2.91** (I1 ≈ 7.5× cheaper).
- Total ops ratio I1/I0 = 0.925 (compute rule ≤ 1.5 passes).

## 5. Interpretation of statistical result

- D1/D3 fail the *preregistered* threshold (mean ≥ 1/11 = 0.0909): the point estimate 0.0864 is
  strictly below it, and the bootstrap 95% lower bound is 0.0, so the reach advantage is not
  distinguishable from noise at the preregistered level.
- D2 is exactly zero: the prior's content has **no** measured effect; a permuted prior is
  indistinguishable from the learned prior.
- E is significant but is a *search-order* efficiency effect (SHUFFLE = I1), not an improvement of the
  improvement mechanism.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

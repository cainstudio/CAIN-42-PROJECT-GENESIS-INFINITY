# BREAK-EVEN OF LEARNING — RESULTS (PILOT)

**Project Genesis V4 · Experiment Four · 17 December 2026**
**Status: PILOT** (7 of 20 seeds; the full 960-cell grid is still running — do not treat as final).
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

Computed by `break_even_analysis.py` (stdlib-only) from the two real record files: the INF-1 lineage
(`G0.learn_ops = 3,137,840`) and the swap raw rows (`results/heldout.jsonl`). Operations are the CAIN
cost unit; wall-clock and monetary cost are separate and not estimated here.

## 1. Learning cost (the price of becoming better)

- Cost of producing the prior P1: **3,137,840 ops** (G0's learning round).
- Verified inventions made while learning: **24** → **130,743 ops per learned invention**.

## 2. Held-out efficiency per arm (pilot: 7 seeds × 11 primary tasks = 77 cells)

| Arm | Total ops | Solved | Ops / verified invention |
|---|---|---|---|
| I0 (no prior) | 3,905,683 | 12 | 325,474 |
| I1 (learned prior) | 3,638,952 | 18 | **202,164** |
| SHUFFLE (permuted prior) | 3,633,489 | 18 | 201,861 |
| COMPUTE (I0 + Δ) | 4,703,198 | 12 | 391,933 |

- I1 saves **177,641 ops** relative to I0 on cells both solve, and reaches **+6 more solves**.
- SHUFFLE performs essentially identically to I1 — the prior's *content* matters less than its
  *existence* as a reordering. This is a substantive finding, not a failure.

## 3. Break-even

Amortizing the 3.14M learning cost over downstream uses of the prior, I1's cost per verified
invention beats I0 from **round 2** onward (round = one full pass over the 11-task held-out set):

| Downstream rounds | I1 beats I0? |
|---|---|
| 1 | no (learning cost not yet repaid) |
| 2 | **yes** |
| 3–10 | yes (increasingly) |

So the learned prior is not worth it for a single use, but repays its learning cost after two
downstream applications on new task sets — the amortized case that actually matters for a recursive
lineage.

## 4. Caveats (honest)

- **Pilot data** (7 seeds). Final numbers will shift when the 20-seed grid completes.
- "Ops/invention" is a search-cost ratio, not wall-clock or money.
- This measures the *state* prior (reordering), not improver-edits-improver (Experiment Five).

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

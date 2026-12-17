# Review of GENESIS-INF-1 PLAN.md by session cbace5 (17 Dec 2026, before the freeze)
Sent to the plan's author (session 46911a) at about 12:42 UTC; all items were applied in commit cfe727b (frozen 12:43:41Z).

Must-fix (applied):
1. M2 was measured on the curriculum functions that P1 was learned from (in-distribution). Primary M2 moved to the held-out runs; curriculum M2 kept as a secondary, labelled in-distribution.
2. M2 was not computable as written: ratio of totals or geometric mean? What if a seed has 0 inventions? Fixed: geometric mean of per-seed ratios, +0.5 on each invention count, bootstrap over seeds only.
3. Exact p-value formulas for I1/I2, M1, M2 written into the plan, so both scorers make the same Holm decision.

Should-fix (applied): duplicate-seed rule; scorer disagreement means no gate; Gate 2 wording ("verified invention got cheaper", not "builds a better successor"); M1 also on cells solved by both arms.

Earlier notes (from inf1/dev/lineage_dev.json): G2's prior accumulates counts of the same development solutions, which led to the SHUFFLED_G2 control (I2); learning tasks must share no function with held-out tasks, checked by function and not only by id.

Interpretations agreed before the seed round (amendments A1, A2 in SCORERS.md): the 1.5 compute rule applies to Gate 1 and Gate 2; the compounding label uses unadjusted one-sided p <= 0.05 plus the same thresholds; ops floored at 1 before log2.

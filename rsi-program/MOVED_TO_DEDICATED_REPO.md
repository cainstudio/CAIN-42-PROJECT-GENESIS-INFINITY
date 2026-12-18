# This programme now lives in its own repository

From 18 Dec 2026 ~12:20 UTC the RSI programme continues in **https://github.com/cainstudio/cain43-rsi-improver-001** (Apache-2.0, owner's decision). The files in this directory stay as published at 6367829 and are not edited, with two additive exceptions: this note, and the B1 result below.

**Correction (B1).** `bottlenecks/RSI_CRITICAL_BOTTLENECKS.md` and `RSI_RESEARCH_PRIORITY_MATRIX.json` here rank "acceptance decided by evaluation noise" first, based on a pilot correlation of −0.02. That inference was wrong. A direct test (16 random edits × 4 independent sets of 20 development instances) shows single-edit effects replicate, with r = +0.76. The −0.02 was a selection artefact. See `diagnostics/B1_RESULT_AND_CORRECTION.md` (copied here) and the raw files next to it.

What is in the dedicated repository and not here:
- `GENERATIVE_RSI_BASELINE.md`: the frozen G0 improver, stage-by-stage audit, human-supplied knowledge.
- `preregistration/GENERATIVE_RSI_PREREGISTRATION_DRAFT_v1.md`: next study, **draft, not frozen**; reviewed informally by 0aa395 (`reviews/`).
- `tools/reach.py`: frozen blind reachability tool.
- `heldout/fcb/COMMITMENT.md`: 0aa395's sealed failure-case benchmark (hashes only).
- `MANDATES_AND_DELIVERABLES.md`: which file answers which requirement, and what is not done.

ITI-1 itself stays in `../iti1/` of this repository (frozen 92a2521; running).

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED

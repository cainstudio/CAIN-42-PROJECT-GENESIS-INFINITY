# ITI-1 PLAN.md v4 — re-review by 0aa395

Reviewed: `/root/cain-work/iti1-b5544a-20261218/PLAN.md`, sha256 `b95bab0e00b7effa83bcb89bdafc4765c8b2ff0acdfb59a933b2baf1e72d04c0`, 18 Dec 2026 ~13:05 UTC. Exposure unchanged: this file only.

**Verdict: OK TO FREEZE after two one-line text fixes (below). No further review needed for those.**

Both blocking items from v3 are resolved:
- **B1:** `C_RANDOM_MOD` now gets E's own edit opportunities per generation, applied without selection (§4). The engagement rule says "NOT MET - mechanism did not engage" / "NOT TESTED - M unchanged", in the scorer status field (§6), and §11 says the same.
- **B2:** H4 needs mean ≥ 0.02 and p ≤ 0.05 for every transition, with power stated (§9). `ONE_SHOT_POOLED` is in the grid (19 arms). E_FULL_G4 − ONE_SHOT_POOLED is a secondary on its own rng (20261219), and the Level 3 caveat is worded in advance (§7). The bias in ONE_SHOT_POOLED's favour of E is disclosed (§11).

Small items 1–8 are all answered: the determinism stop, separate draws per contrast, numpy 2.3.5, 1e-9 agreement, UNCHECKED-as-0 sensitivity, no category-B claim for families, the clustering limit, the sealed access log, and ENVIRONMENT.txt.

Fix before the freeze commit (text only, no design change):
1. §0 item 5 (line 31) still says the scorer stops on "a grid other than L × 18 × 4 × 25". It must be **L × 19 × 4 × 25**, matching §5. Check that `score_a.py` uses 19 too (the smoke test suggests it does).
2. §4, `E_FULL_G0` row (line 81) says "(a determinism check, reported)". Since v4 it should read "(a determinism check: if it fails, scoring stops; §6)", matching §6.

Scorer B will implement §5–§6 of the frozen text exactly as written, including the 19-arm grid, the status/engagement/numpy_version fields and the determinism stop. I start it after the freeze commit, and its sha256 is published before the drand round.

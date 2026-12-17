# GENESIS Stage 2 — draft plan: can a generic mechanism replace hand-written invention?

**Status: DRAFT. Not frozen. No final seeds exist.** A peer session reviews it before the freeze.

## Question

In RSI-SO-2, "primitive invention" means unlocking a hand-written program family (V5/V6). GENESIS_BASELINE_001 shows that two of the three families make programs that were **already expressible** in the frozen vocabulary as depth-3 compositions. Can a **generic** mechanism do the same job: one that makes no reference to any family or task, at the same operation budget? Does what it finds also work on **task families never seen in development**?

## Arms (same SO-2 runner, same seeds, same 1,200-op task budget)

| Arm | What changes |
|---|---|
| HAND (G0) | original FULL_RECURSIVE_META_V3: V5/V6 hand families unlocked after recurring failure |
| GENERIC | after the same recurring-failure trigger, unlock **one more level of nesting** over the frozen V0 combinators (`stage1` may itself be a `TWO_STAGE_COMP`). Candidates come from the frozen V0 library, ordered by size. No family names, no task names. Same 400-op invention budget |
| NO_INVENTION | original NO_V5_EVOLUTION |
| COMPUTE | NO_INVENTION given extra ops equal to GENERIC's measured mean invention cost |
| GENERIC_ALWAYS | extra nesting from generation 1, no trigger. Tests whether the trigger matters |

## Task sets

1. The original 11 SO-2 held-out tasks, reported **per family**. The 3 tasks with development twins are reported separately.
2. **NEW-HO**: 10–12 new functions in sequence, window and state families. Each is written and hashed **before** any GENERIC code is run on it, and no development task uses the same function. Mix: about half expected to be reachable by depth-3 V0 composition, half not, the split judged by a peer, not by me.

## Primary tests (both seed sets, n = 20 each, seeds from a future drand round)

- **P1:** GENERIC − NO_INVENTION on NEW-HO ≥ 0.05, CI low > 0, ops ratio ≤ 1.5.
- **P2:** GENERIC − COMPUTE on NEW-HO ≥ 0.05. The gain must not be explained by extra ops.
- **P3:** GENERIC is non-inferior to HAND on the original 11 tasks, margin 0.05.
- Holm correction across P1–P3. Zero false positives required.

## What each result would mean

- P1 and P2 pass: a generic, automatically applied invention operator extends reach to unseen families. This is the first Stage 2 gate and evidence for breaking bottleneck A.
- P3 passes but P1 fails: generic nesting can replace the hand families, but does not transfer to new families.
- All fail: the SO-2 effect depended on hand-written families. G1 must not claim invention.

## Development before the freeze

Development seeds 560000+ (the SO-2 development range) only. No NEW-HO task is run before the freeze, except one smoke test on a hashed dummy.

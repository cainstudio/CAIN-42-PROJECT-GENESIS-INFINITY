# Gap Analysis, Unified Architecture, and Engineering Priorities — 17 December 2026

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

## Part 1 — Current state of CAIN's recursive-improvement mechanisms (assessed 17 Dec)

Assessed from the live tree and frozen artifacts. This is a factual inventory, not a claim.

| Mission-2 component | Status | Where |
|---|---|---|
| A. Discovery engine | **Exists** | `cain/meta_v3` discovery lists, SO-2 `DISCOVERY_IDS`; bottleneck map documents failure patterns |
| B. Invention engine | **Exists, characterized** | V5/V6 hand-written families (SO-2); `stage2/generic_inventor.py`; expressibility shown ≠ reachability |
| C. Experimentation engine | **Exists** | SO-2/HO/omega/improver2 runners; preregistration + drand seeds |
| D. Verification engine | **Exists, strong** | fail-closed gate, frozen hashes, independent scorers (A/B), function-level contamination audit |
| E. Meta-improvement engine | **Exists, null so far** | IMPROVER-2 (17 Dec): self-directed meta produced no policy change — measured noisy gradient |
| F. Selection engine | **Exists, weakest link** | selects on solver-improvement; correlates +0.3 with improver-improvement (BOTTLENECK §F) |
| G. Inheritance engine | **Exists** | lineage.py, prior transfer P1/P2 (INF-1), SO-4 successor inheritance |
| H. Transfer engine | **Exists, negative** | leave-one-domain-out, NEW-HO plan; transfer within-family only so far |
| I. Research-direction engine | **Partial** | bottleneck map + preregistered priorities; no learned direction-setting |
| J. Failure-learning engine | **Partial** | failure memory (S3) and meta-diagnosis (S4) measured ≈ 0 effect |

**The improver-improves-improver result to date is negative and honestly reported:** IMPROVER-2 found no causal RSI advantage, no successor advantage, no compounding — with a *measured* cause (meta-eval noise + representation saturation), not hand-waving.

## Part 2 — Gap analysis

| # | Gap | Evidence | Fresh-research source that addresses it | CAIN action |
|---|---|---|---|---|
| G1 | Meta-eval gradient too noisy (one episode per meta-trial) | IMPROVER-2 §4 | MASS pairwise self-judgment; HGM descendant scoring | variance-reduced meta-eval |
| G2 | Selection targets wrong objective | BOTTLENECK §F (+0.3 corr) | HGM CMP / metaproductivity | descendant scoring |
| G3 | Improver representation saturated (4–10 slots) | IMPROVER-2 §5.2 | DGM/MASS richer representations | larger composable space |
| G4 | No break-even confirmation across field | 16 Dec notes | (gap persists — CAIN leads) | keep INF-1 M1/M2 |
| G5 | Transfer only within-family | GENESIS_BASELINE_001 §G | RSI-Env/AIDE² transfer protocols | NEW-HO no-twin held-out |
| G6 | Collapse guards not wired | — | M1 (exogenous verif.), M2 (seed replay), M3 (diversity) | repetition/diversity guard |

## Part 3 — Unified architecture (one loop, not ten demos)

The ten components already exist; what is missing is that they currently pass evidence through separate directories. The unified loop below is the **contract**, not a new codebase — each arrow is an existing artifact path.

```
OBSERVE (runs/logs) → DISCOVER (bottleneck map, failure patterns)
   → HYPOTHESIZE (preregistration) → INVENT (inventor/generic inventor)
   → IMPLEMENT (runner) → EXPERIMENT (drand-seeded arms)
   → VERIFY (fail-closed gate + independent scorers A/B + function-level audit)
   → ATTRIBUTE (causal ablation: compute-matched controls, swap test)
   → SELECT (→ descendant scoring, G2) → INHERIT (lineage + provenance)
   → TRANSFER (held-out/no-twin) → IMPROVE THE IMPROVER (meta layer)
   → REPEAT (next generation from the selected successor)
```

The three changes that turn "ten demos" into "one organism" are: (1) one shared lineage ledger (already `genesis_ledger.json`), (2) selection rewritten to score descendants (G2), (3) meta-eval variance reduction (G1). The rest is already connected.

## Part 4 — Engineering priorities (ranked by value-per-compute)

**P0 (do this session):**
1. Implement **descendant/metaproductivity selection** for the improver (HGM CMP, targets G2).
2. Implement **variance-reduced meta-eval** — common random numbers + pairwise comparisons (targets G1).

**P1 (next):**
3. Richer improver representation (targets G3).
4. Repetition/diversity guard in meta-eval (targets G6).

**P2 (continuing):**
5. NEW-HO no-twin transfer experiment (targets G5).
6. Keep break-even accounting in every experiment (targets G4).

## Part 5 — Acceptance levels: where CAIN stands (honest)

| Level | Requirement | Status |
|---|---|---|
| 1 — Functional improvement | reproducible task-solve gain | **Shown** (SO-2/OMEGA, within-family; heavily caveated) |
| 2 — Improver improvement | improvement mechanism gets better | **Negative so far** (IMPROVER-2 null; INF-1 pending) |
| 3 — Recursive improvement | improved mechanism → stronger successor | **Not demonstrated** |
| 4 — Generational compounding | multiple gens, compute-controlled | **Not demonstrated** |
| 5 — Transferable RSI | survives protected/unfamiliar/independent eval | **Not demonstrated** |
| 6 — Independent reproduction | outside evaluators reproduce | **0 replications** |
| 7 — Continuous research organism | persistent auditable system | **In progress** (ledger, prereg, lineage exist) |

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

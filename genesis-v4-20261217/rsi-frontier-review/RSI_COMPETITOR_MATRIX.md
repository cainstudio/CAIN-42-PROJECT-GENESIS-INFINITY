# RSI Competitor Capability Matrix — 17 December 2026

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
All "claims" are the systems' own reported results unless marked **REP** (reproduced, incl. by CAIN). Nothing here is an independent external replication unless the column says so.

Columns: **I** = Improver self-modification · **SW** = swap test (improver-improver at identical start, matched budget) · **SEL** = selection targets metaproductivity (descendants) not just task score · **TRF** = claimed cross-domain transfer · **ECON** = per-unit break-even measured · **VERIF** = exogenous (non-self) verification · **COLL** = collapse/diversity guards · **REP** = reproduced independently.

| System | I | SW | SEL | TRF | ECON | VERIF | COLL | REP |
|---|---|---|---|---|---|---|---|---|
| AIDE² [2609.26457] | yes (own code) | partial | no (hidden-benchmark score) | yes (weather) | no | hidden eval (but self-run) | partial (reward-hack ↓) | 0 |
| Infinity Machine [2610.35579] | yes (gated genome) | no | no | partial | cost-ratio cap (≤1.5×) | kernel gate + independent verifier | partial | 0 |
| Darwin Gödel Machine [2505.22954] | yes (codebase) | no | **no** (benchmark score) | yes (full Polyglot) | no | compile+edit gate | archive diversity | 0 |
| Huxley-Gödel Machine [2510.21614] | yes | no | **yes (CMP)** | yes (other LLMs) | CPU-hour aware | compile+edit gate | archive | 0 |
| MASS [2610.12176] | weights (LoRA) + workflow | no | no | uneven (0.94–1.6×) | per-output-token | self-judge (external only to measure) | n/a | 0 |
| RSI-Env [2611.01736] | model+harness | no | no | no (regressions) | time-budgeted | Host Controller | n/a | 0 |
| Organon [2610.33046] | yes (runtime revision) | no | no | yes (benchmarks) | no | fixed verifier | n/a | 0 |
| Épi [2610.24944] | yes (methods) | no | no | yes (FrontierOR) | model-cost aware | fixed verifier + blind re-check | branching | 0 |
| AI Theorist [2610.02417] | yes (playbook) | no | no | yes (prospective) | no | hidden answers + numeric verifier | safeguards | 0 |
| Flex-RSI [2611.08946] / FrontierRSI | (benchmark) | — | — | — | fixed budget | held-out validation | — | — |
| **CAIN-42 (this project)** | yes (numeric/C++ improver) | **yes (IMPROVER-2, INF-1)** | **planned (next)** | partial (INF-1 far/near) | **yes (INF-1 M1/M2; ops-ratio caps)** | **fail-closed gate + drand seeds + function-level contamination audit** | fresh seeds/gen; repetition guard planned | 0 |

## What the matrix says

1. **Nobody does the swap test at CAIN's rigor.** CAIN is alone in preregistering improver-improver comparisons from identical starts at matched budget (the Chen/Zhu/Zheng standard). Every competitor column "SW" is empty or partial.
2. **Only HGM selects on metaproductivity.** Its CMP metric (score a candidate by its descendants) is the field's clearest fix for the "improves solvers but not improvers" trap CAIN measured in BOTTLENECK_MAP §F. CAIN is positioned to implement and *independently test* it in a cheap numeric domain — something HGM does not isolate.
3. **CAIN is one of very few measuring break-even economics.** The field reports aggregate cost; CAIN reports cost per verified improvement and break-even in held-out tasks.
4. **Exogenous verification is CAIN's structural advantage** and the field's own recommendation (M1). The risk is that CAIN's "improver" is numeric/C++ and tiny, so the *magnitude* of what it can express lags the LLM-based competitors — a deliberate trade for controllability and reproducibility, but a real ceiling to state.

## Promising mechanisms CAIN has NOT yet implemented or properly tested (from fresh research)

1. **Metaproductivity/descendant selection (HGM CMP)** — untested in CAIN; targets the measured improver-selection bottleneck.
2. **Variance-reduced meta-eval (common random numbers, pairwise judgments)** — the measured IMPROVER-2 blocker; MASS's pairwise-comparison insight.
3. **Verified-experience distillation only (ASCENT)** — CAIN distills by feature counts; has not yet tested *excluding* unverified trajectories.
4. **Repetition/diversity guardrails (aTTT, M3)** — not yet wired into meta-eval.
5. **Cost-ratio acceptance gate (Infinity Machine)** — partially present (ops caps); not yet as a *selection* criterion.
6. **Learned mutate/backtrack policy (EFT)** — CAIN's search schedule is hand-fixed; the "practice phase" is unimplemented.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

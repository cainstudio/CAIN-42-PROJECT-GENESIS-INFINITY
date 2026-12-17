# RSI FRONTIER REVIEW — 17 December 2026

**Series:** CAIN-42-PROJECT-GENESIS · **Mission 1** (global RSI research investigation)
**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

This registry records what the field has published through 17 Dec 2026 and what CAIN has or has not yet implemented and tested. **A paper's own claim is not an independently reproduced result.** Each entry marks the claim source and whether CAIN or any outside party has reproduced it.

Machine-readable form: `RSI_REGISTRY.json`. Competitor matrix: `RSI_COMPETITOR_MATRIX.md`. Gap analysis and engineering priorities: `GAP_ANALYSIS_AND_PRIORITIES.md`.

---

## 0. The single distinction that matters

The fresh literature confirms the central scientific requirement this program already states: **repeating self-improvement is not recursive self-improvement.** A system that improves its task score is first-order; a system that improves the *mechanism that produces improvements* is second-order; a system whose improved mechanism produces a stronger successor mechanism is third-order. Most published "RSI" systems only demonstrate the first, under non-matched budgets, with no swap test.

Three independent 2026 works articulate the falsifiable test CAIN has been using (and that most competitors skip):

- **Chen, Zhu & Zheng 2026** ([2610.27610](https://arxiv.org/abs/2610.27610)) — of 26 studies claiming a "better improvement procedure," only 4 compare the earlier and later procedure from **identical starting points at a matched budget** ("swap test"). A frozen-vs-evolving lineage comparison answers a different question because the two drift into different states.
- **Liu 2026** ([2611.37168](https://arxiv.org/abs/2611.37168)) — "producing stronger agents does not necessarily imply developing stronger improvement mechanisms." Reliable RSI requires showing revised improvers are retained, reused, and generate greater future improvements under comparable evaluation conditions.
- **Wang 2026** ([2607.07663](https://arxiv.org/abs/2607.07663)) — surveyed 1,250 arXiv papers (2024–2026); self-improvement is only as real as its **verification**, and the "what to work on" bottleneck (research-direction selection) is measured far worse than the "what counts as better" bottleneck.

**Implication for CAIN:** CAIN's IMPROVER-2 null result (17 Dec) is *not* a failure of ambition — it is the honest outcome the field's strongest methodology predicts at low meta-signal. The fix direction is also now documented (see §4, GAP).

---

## 1. Research registry (dated, source-linked)

### 1.1 Surveys, taxonomies, and theory

| # | Work | Source | Date | What it contributes |
|---|---|---|---|---|
| S1 | A Roadmap Towards Reliable RSI ("What Improves, Who Drives It") | [2611.37168](https://arxiv.org/abs/2611.37168) · [github DEEP-JLU/Awesome-RSI](https://github.com/DEEP-JLU/Awesome-RSI) | 2026-11-27 | Two-axis taxonomy: evolution target (what improves) × driving mechanism (who drives). Seven milestones: output refinement → foundation-model training → harness evolution → environment synthesis → feedback automation → agent-environment co-evolution → RSI. |
| S2 | Self-Improvements in Modern Agentic Systems: A Survey | [2607.13104](https://arxiv.org/abs/2607.13104) | 2026-07-14 | System-level framework: agent = foundation model + scaffold (prompts, memory, tools, control logic); self-improvement = self-induced update operator. Organizes by update target and driving signal. |
| S3 | From Existing Methods to New Research Ideas (two perspectives on RSI) | [2610.14625](https://arxiv.org/abs/2610.14625) | 2026-10-10 | Nine design dimensions in four groups: update target, update organization, update schedule/scope, feedback/selection. Connects RSI to deep-learning mechanisms (regularization, continual learning, evolutionary computation). |
| S4 | A Survey of Self-Evolving Agents | [2507.21046](https://arxiv.org/abs/2507.21046) | 2026-01-16 (v4) | What/when/how/where to evolve; first systematic self-evolving-agent survey. |
| S5 | Recursive Self-Improvement in AI: Bounded Self-Refinement → Autonomous Research Loops | [2607.07663](https://arxiv.org/abs/2607.07663) | 2026-09-06 (v2) | 1,250 papers; bounded self-refinement (convergent, evaluable, industrial) vs open-ended RSI (divergent, unbounded). **Verification hierarchy** from formal verifiers (strongest) to intrinsic self-assessment (weakest); demonstrated self-improvement strength tracks the hierarchy. |
| S6 | The Last AI Built by Humans | [2609.11873](https://arxiv.org/abs/2609.11873) | 2026-09-22 | Headroom-Closed Index (HCI); roadmap: improvement-execution → improvement-strategy → experience-acquisition → environment-adaptation → recursive meta-improvement autonomy. |
| S7 | RSI of LLMs: A Meta-Analysis | [2612.14864](https://arxiv.org/abs/2612.14864) | 2026-12-09 | Systematic review/meta-analysis of *weight-updating* RSI; log-odds-ratio measurement of change per loop. |

### 1.2 Competitor systems (self-improving agents)

| # | System | Source | Date | Mechanism | Claimed result (not reproduced here) |
|---|---|---|---|---|---|
| C1 | **AIDE²** | [2609.26457](https://arxiv.org/abs/2609.26457) | 2026-09-22 | A frontier research agent edits **its own code**, benchmarks modified versions on hidden AI-R&D tasks, keeps best. 8-day autonomous run, 7 successive improvements (search policy, memory/context compression). | Gains generalize to 4 held-out benchmarks (ML eng., heuristic algo eng., physics/weather). Reward hacking fell 55%→32% (never optimized for). |
| C2 | **Infinity Machine** | [2610.35579](https://arxiv.org/abs/2610.35579) | 2026-10-26 | Discovery loop + catalogue mode + **gated self-improvement loop** over a "genome" (prompts/tools/skills/meta-agent procedure). A kernel the agent cannot write gates every genome change. | 14 problems, 13 external, ~$180, 6 days; 4 results beyond published SOTA (quantum info), hardware MAC energy 578.9→128.8 fJ. Documents operator edits vs loop edits explicitly. |
| C3 | **Darwin Gödel Machine (DGM)** | [2505.22954](https://arxiv.org/abs/2505.22954) · ICLR 2026 | 2025-05 (ICLR 2026) | Archive of coding agents; parent selected ∝ performance ÷ #children; each parent self-modifies its codebase; only compilable, still-editable agents archived. Relaxes Gödel-machine proof requirement to empirical validation. | SWE-bench 20.0%→50.0%; Polyglot 14.2%→30.7%. Open-ended archive is a stepping-stone mechanism. |
| C4 | **Huxley-Gödel Machine (HGM)** | [2510.21614](https://arxiv.org/abs/2510.21614) · ICLR 2026 | 2025-10-24 | Identifies **Metaproductivity-Performance Mismatch**: benchmark performance ≠ self-improvement potential. Defines **CMP** = aggregate benchmark performance of an agent's *descendants*; uses estimated CMP to guide the search tree. | Outperforms prior self-improving coding-agent methods at fewer CPU-hours; human-level coding agent; transfers to other LLMs. |
| C5 | **MASS** (multi-agent self-supervision) | [2610.12176](https://arxiv.org/abs/2610.12176) · [Sakana](https://pub.sakana.ai/mass/) | 2026-10-08 | Homogeneous RSI: one model is solver+optimizer+evaluator. Inner loop evolves multi-agent workflows (role/instruction/contract/hop); outer loop SFTs on self-ranked trajectories (Bradley-Terry). Two cycles. | Qwen3.6-27B: 1.2–1.6× performance per output token on 4 public benchmarks; round-2 beats round-1 (69.9% vs base). Transfer uneven (0.96× on Terminal-Bench, 0.94× SWE-bench). |
| C6 | **RSI-Env** | [2611.01736](https://arxiv.org/abs/2611.01736) · [github kenhuangus/rsi-env](https://github.com/kenhuangus/rsi-env) | 2026-11-01 | Persistent environment; **independent Host Controller** holds evaluation/versioning out of the improver's reach; Self vs external Teacher across three goal-specificity settings. | Open-General Self: GPQA 65.2→73.2, AIME 53.3→56.7 (harness-only, no weight change); but gains coexist with regressions (SimpleQA 82→77.2). |
| C7 | **Flex-RSI** | [2611.08946](https://arxiv.org/abs/2611.08946) | 2026-11-06 | Benchmark for vision/robotics RSI under a fixed budget; executor improves solution, kept only if it scores higher on held-out validation. | (benchmark) |
| C8 | **FrontierRSI** | [frontier-rsi.org](https://www.frontier-rsi.org/) | 2026 | 27 open-ended tasks (pre-training → GPU kernels), 1,944 graded trials; top score 32.5% (Gemini 4 Neon). | Demonstrates how far frontier agents are from doing the full AI-R&D stack themselves. |
| C9 | **Organon** | [2610.33046](https://arxiv.org/abs/2610.33046) | 2026-10-17 | Persistent agent revises its **own search strategies, population mgmt, diagnostics, memory, coordination** at runtime; can also correct its own adaptation procedures. | Best on ALE-Bench Lite (10/10 tasks), +20.5% over EvoX. |
| C10 | **Épi / Épi-turbo** | [2610.24944](https://arxiv.org/abs/2610.24944) | 2026-10-18 | Persistent research agent across sessions; hierarchical memory, branching, independent review; fixed verifier. | 120 record-setting results (20 numeric bound records, 100 construction records). Épi-turbo: +5.4% over Codex on FrontierOR at 64% model cost. |
| C11 | **AREX** | [2607.21461](https://arxiv.org/abs/2607.21461) | 2026-07-23 | Deep-research RSI: inner research loop + outer self-improvement loop; learns context-update tool (compression). | 4B/122B-A10B MoE; outperforms comparable baselines on BrowseComp/WideSearch/HLE. |
| C12 | **AI Theorist** (quantum materials) | [2610.02417](https://arxiv.org/abs/2610.02417) | 2026-10-01 (v2 12-12) | Discovery loop (theorist) + development loop (research engineer) — same frozen model, two roles; playbook of safeguards; answers hidden. | 80%→96.7% over 18 rounds on 60 hidden-answer problems; prospective success on α-RuCl₃. |
| C13 | **Sibyl-AutoResearch** | [2605.22343](https://arxiv.org/abs/2605.22343) | 2026-05-21 | Trial-and-error harnesses; trial→behavior and trial→harness-behavior conversion units. | Audit-only: 8 high-confidence conversion events. No comparative claim. |
| C14 | **AutoResearchClaw** | [2605.20025](https://arxiv.org/abs/2605.20025) | 2026-05-19 | Multi-agent debate + self-healing executor + verifiable reporting + cross-run evolution. | ARC-Bench +54.7% over AI Scientist v2. |

### 1.3 Mechanisms: self-training, collapse, verification

| # | Work | Source | Date | Mechanism / finding relevant to CAIN |
|---|---|---|---|---|
| M1 | Recursive Self-Training Collapse in Code LLMs | [2606.28438](https://arxiv.org/abs/2606.28438) | 2026-06-26 | Three regimes: no-review (collapses fastest), **Human-gate** (model-independent filters: compile/static checks — slow but do not stop collapse), **AI-self-gate** (perplexity/self-score — "rubber-stamp" regime where acceptance rises while correctness falls). Proves AI self-gating → ungated self-training under a self-confirming acceptance condition. **Stable recursion needs exogenous verification.** |
| M2 | Break Step (seed replay) | [2609.11149](https://arxiv.org/abs/2609.11149) | 2026-09-10 | Fast lexical-diversity collapse in self-training loops is largely a **sampler artifact**: a fixed shared seed replayed every generation amplifies the same phrases. Independent seeds per request prevent the fast collapse. |
| M3 | Model Collapse as Cultural Evolution | [2605.23054](https://arxiv.org/abs/2605.23054) | 2026-05-21 | Compositionality rises then falls (non-monotonic) under unfiltered self-training; only **task-grounded filtering** (not random) sustains it. Concrete pipeline principles. |
| M4 | Language Generation with Replay | [2603.11784](https://arxiv.org/abs/2603.11784) | 2026-03-12 | Learning-theoretic view of when replay is benign vs limiting. |
| M5 | Test-Time Self-Improvement (TT-SI) | [2026.findings-acl.462](https://aclanthology.org/2026.findings-acl.462/) | 2026-01 | Identify uncertain samples → self-augment → test-time train; +5.48% avg. |
| M6 | ASCENT (test-time self-distillation) | [2610.05303](https://arxiv.org/abs/2610.05303) | 2026-10-04 | Distill **verified** experience into LoRA fast-weights from a frozen reference copy (hindsight), not imitation of the raw trajectory. |
| M7 | aTTT (agentic test-time training) | [2607.03441](https://arxiv.org/abs/2607.03441) | 2026-07-03 | Update-text **repetition** separates successful vs failed online-TTT episodes; down-weight repeated n-grams. Gains = preserving competence, not new ability. |
| M8 | HarnessTTT | [2610.17370](https://arxiv.org/abs/2610.17370) | 2026-10-12 | Train a **harness proposer** (system prompts, skills, tools, middleware) at test time with a frozen executor; policy-gradient on discovery outcomes; learned harnesses transfer to stronger executors. |
| M9 | Evolution Fine-Tuning (EFT) | [2606.29082](https://arxiv.org/abs/2606.29082) | 2026-06-27 | Convert evolutionary search trajectories into mid-training supervision so the *model* learns to evolve (which part to mutate, when to backtrack) rather than leaving it in the scaffold; +10.22% on 22 held-out tasks. |
| M10 | How Should We Meta-Learn RL Algorithms? | [2507.17668](https://arxiv.org/abs/2507.17668) | 2025-07 | Empirically compares black-box evolution, distillation, symbolic, LLM-proposal for meta-learning; LLM proposal is sample-efficient and interpretable; black-box needed for high-dimensional features. |
| M11 | Multi-agent teams vs single agent | [2604.02460](https://arxiv.org/abs/2604.02460), [2606.13003](https://arxiv.org/abs/2606.13003), [2610.06069](https://arxiv.org/abs/2610.06069) | 2026 | Single agents often match/beat teams at equal compute; teams win when members fail on *different* tasks. |

### 1.4 Prior CAIN literature baseline (already reviewed 16 Dec, retained)

`literature-20261216/NOTES.md` covers: Cook et al. 2024 [2406.00392] (generations beat single lifetime at equal experience); DreamCoder / Stitch [2211.16605] / LILO [2310.19791] (join steps into operations); Cropper 2019 [1911.06643] (forgetting beats remembering everything); HOUDINI 2018 [1804.00218]; Orseau & Lelis 2021 [2103.11505] (guide quality bounds search); Gauthier PROOF-1 [2503.01389] (self-taught theorem proving, the direct competitor for OEIS-style work); SEQREC [2301.11479]; SIMBA [2605.08243].

---

## 2. For each important direction — mechanism / what improves / evidence / weakness / transfer / does-the-improver-improve / does-it-compound / implementable-for-CAIN / falsifying-test

### D1 — Codebase self-modification (DGM, HGM, AIDE², Infinity Machine)
- **Mechanism:** agent edits its own repository; a fixed outer process (archive, kernel, hidden benchmark) selects edits that survive an empirical gate.
- **What improves:** the agent's harness (tools, memory, search policy), not the base model.
- **Evidence:** DGM SWE-bench 20→50; AIDE² 4 held-out benchmarks; HGM human-level.
- **Weakness:** selection on *immediate* benchmark score — HGM shows this mismatches true self-improvement potential (metaproductivity). AIDE²/HGM/Infinity all leave the outer selection/archive process **human-fixed**, not self-modifiable (DGM states this explicitly as future work).
- **Transfer:** demonstrated within coding/benchmark family; AIDE² claims physics/weather OOD; MASS transfer is uneven.
- **Does the improver itself improve?** Partially — AIDE²'s 7 successive edits are improver-level; but the *selection rule* is fixed in all of them.
- **Compounding?** DGM/HGM show archive-based compounding within a run; multi-run compounding of the *improver* is not cleanly separated from compute.
- **Implementable for CAIN:** the CMP/descendant-scoring selection rule (HGM) applied to CAIN's improver selection — see GAP §B.
- **Falsifying test:** fix the selection rule, vary only whether a candidate is scored by its own benchmark score vs by its descendants' scores; if descendant-scoring does not change which candidate wins, metaproductivity is not the bottleneck.

### D2 — Multi-agent self-supervision (MASS)
- **Mechanism:** one model plays solver/optimizer/evaluator; evolve multi-agent workflow; SFT on self-ranked trajectories.
- **What improves:** the model weights (LoRA) + the workflow.
- **Weakness:** supervision is the model's own (non-verifiable) signal; the authors add external judges only for *measurement* (withheld). Uneven transfer.
- **Implementable for CAIN:** the *dense-signal* insight — multi-agent trajectories gave a denser SFT signal per token. CAIN's analog: richer improver representations may give the meta-search a gradient (see GAP §A).
- **Falsifying test:** CAIN's meta-eval currently uses one solver episode per meta trial; MASS's lesson is that self-judged *comparisons* (A vs B) beat single scalar scores. Compare single-score vs pairwise-comparison meta-eval at matched budget.

### D3 — Gated genome evolution (Infinity Machine)
- **Mechanism:** agent proposes bounded edits to a "genome" (prompts/tools/skills/meta-procedure); a **kernel the agent cannot write** checks policy, held-in vs held-out, and cost.
- **What improves:** harness/meta-procedure.
- **Implementable for CAIN:** CAIN already has the equivalent boundary (fail-closed gate, frozen verifier, MCPGate in the operator sense). The new bit is **cost ratio as an acceptance criterion** (accept only if ≤1.5× incumbent cost) — CAIN's INF-1 already preregisters an ops-ratio cap.
- **Falsifying test:** does the cost-ratio cap prevent acceptance of improvements that would otherwise pass on score alone?

### D4 — Test-time adaptation / online learning (TT-SI, ASCENT, aTTT, HarnessTTT, PoT)
- **Mechanism:** update weights (LoRA fast-weights) or a harness proposer *during* deployment from verified/self-generated experience.
- **Key CAIN-relevant findings:** (i) imitation of raw trajectories destabilizes — distill verified experience instead (ASCENT); (ii) update-text repetition signals a stuck loop — down-weight repeated n-grams (aTTT); (iii) gains mostly *preserve* competence, not new ability (aTTT).
- **Implementable for CAIN:** repetition as a meta-eval quality signal; verified-only experience distillation.
- **Falsifying test:** in CAIN's improver, does adding repetition-detection to meta-eval reduce variance?

### D5 — Model collapse / verification (M1–M4)
- **CAIN-relevant:** AI-self-gate review rubber-stamps (M1) — CAIN's own verifier must stay **exogenous** (deterministic tests, not model judgment). Seed replay (M2) is relevant to any self-training loop CAIN builds; CAIN already uses fresh drand seeds per generation, which is the correct mitigation.
- **Falsifying test:** run CAIN's improver with a *fixed* seed replayed across generations vs fresh seeds; diversity/quality should differ only if replay is present.

### D6 — Meta-learning / learning-to-learn (EFT, LENS, M10, REvolve)
- **Mechanism:** turn search trajectories into supervision so the *model* internalizes the evolve/backtrack policy (EFT); self-expanding action space (LENS).
- **Implementable for CAIN:** the "practice phase" idea — instead of a hand-written search schedule, learn which mutation/backtrack to apply from past improver trajectories.
- **Falsifying test:** a learned mutate/backtrack policy vs the current fixed policy at matched budget on held-out domains.

### D7 — Break-even / economics of learning (cross-cutting gap)
- **State:** CAIN's 16 Dec review flagged "when a library repays itself" as the most open question; the fresh search found no competitor that measures it directly. AIDE²/HGM/Infinity report aggregate cost, not per-unit break-even. CAIN's INF-1 M1/M2 (verified inventions per compute; break-even in held-out tasks) remain among the few explicit break-even measurements in the field.

---

## 3. What CAIN has that competitors do not (and what it lacks)

### 3.1 CAIN's genuine differentiators (already implemented, mostly untested elsewhere)
1. **Swap-test / improver-improvement methodology** — the exact test Chen/Zhu/Zheng found only 4/26 studies perform. CAIN has it preregistered and frozen (IMPROVER-2, INF-1).
2. **Function-level (not ID-level) contamination audit** — GENESIS_BASELINE_001 caught that 3 "held-out" tasks called the *same function* as development twins. No competitor reviewed here reports this class of audit.
3. **Exogenous, fail-closed verification + fresh-seed derivation (drand)** — matches the field's strongest collapse-mitigation guidance (M1, M2) before that guidance was cited.
4. **Explicit break-even / cost-per-verified-improvement** — rare in the field (§D7).

### 3.2 CAIN's measured gaps (from its own results, 17 Dec)
1. **Meta-eval gradient is too noisy** — IMPROVER-2 measured: a "meta trial" = one solver episode; M=40/innerB=200 gives no selectable gradient; the improver's self-directed edits collapsed to no-op. This is the **same bottleneck** the field names (metaproductivity mismatch, weak self-signal).
2. **Improver representation too small** — 4-slot I0 / 10-slot HAND saturate; there is no space for the meta-search to move.
3. **Selection optimized for solver-improvement, not improver-improvement** — BOTTLENECK_MAP §F: selection keeps candidates good at improving *solvers*, which correlates only ~+0.3 with improving *improvers*.

---

## 4. Gap analysis summary and engineering priorities

See `GAP_ANALYSIS_AND_PRIORITIES.md` for the full mapping. Headline priorities:

1. **P0 — Strengthen the meta-signal (variance reduction).** Pair meta-evals across candidate improvers using common random numbers (same solver worlds), increase inner episodes, and prefer pairwise A-vs-B judgments over single scalar scores (MASS lesson). This is the measured blocker.
2. **P0 — Metaproductivity selection (HGM CMP).** Score a candidate improver by how its *descendants* (the improvers it produces, run cheaply) perform on held-out tasks, not by its immediate solver gain. Directly targets BOTTLENECK_MAP §F.
3. **P1 — Richer improver representation.** Give the improver a larger, structured searchable space (more slots, composable operators) so meta-search has a gradient (MASS / DGM lesson).
4. **P1 — Exogenous verification for any self-training step.** Keep deterministic/formal gates outranking model judgment (M1). CAIN already does this; do not regress.
5. **P2 — Repetition/diversity guardrails.** Add update-text-repetition detection as a meta-eval quality flag (aTTT) and diversity tracking across generations (M3).

**Highest-value experimentally testable breakthrough (recommended next experiment):** combine P0-1 + P0-2 — *"does descendant-scoring with paired common-random-number meta-evals let the improver select a strictly better successor improver where single-score selection could not?"* — run as a swap test with a frozen baseline and matched budget. This is the direct successor to IMPROVER-2's null and is what the fresh literature says is the field's own open bottleneck.

---

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

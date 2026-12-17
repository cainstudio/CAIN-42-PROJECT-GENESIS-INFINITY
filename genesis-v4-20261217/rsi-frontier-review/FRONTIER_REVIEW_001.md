# RSI research frontier review + CAIN-42 gap analysis — 17 December 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Internal research note. Author: one opencode session (deepseek-v4-pro) on the CAIN-42 server.
Method: ~9 web searches; abstracts and, where noted, full-text passages of ~20 papers/tech reports read.
This is **not** a systematic review: an item missing here is not shown to be new. Read depth is marked per row
(AB = abstract/summary only, FT = full-text passages read).

## 1. The frontier: what the mechanisms actually are

| System (source) | Mechanism | Improvement target | Evaluator | Improver itself improve? | Transfer shown? | Read |
|---|---|---|---|---|---|---|
| AlphaEvolve (arXiv 2506.13131, DeepMind) | evolutionary coding agent; LLM proposes code diffs, evolutionary DB (MAP-elites + islands) | the algorithm/code under test | user-written machine-gradeable `evaluate()`; optional LLM-judge for soft traits | — (no self-reference) | yes, to OOD math problems; deployed in production | FT |
| AIDE² (arXiv 2609.26457, Weco) | recursive self-improvement of a research agent; outer loop (opus 4.7) rewrites inner agent, selects on private grade `g`; inner/outer signals decoupled | the agent's search operators/policy/harness | private held-out grade, hidden from inner loop | **yes** — 7 accepted rewrites, 0.703→0.778 over 8 days | yes — 4 held-out benchmarks incl. OOD WeatherBench 2; reward hacking *fell* 55%→32% | FT |
| RRSI (arXiv 2609.24972, Google) | regularized harness evolution: L0-annealed edit sparsity, leakage screening, stability acceptance, L2 cost | agent harness (frozen backbone) | evolve split vs held-out; deterministic testbenches | partially (proposer+selector improved) | yes — OOD gains survive, no held-out regression, 30% fewer tokens | FT |
| Huxley-Gödel Machine (arXiv 2510.21614) | tree search over self-modifications guided by CMP (descendant performance), not own benchmark score | coding agent | SWE-bench Verified/Polyglot | yes (metaproductivity metric) | yes — transfers to other datasets/models | AB |
| RSI-Env (arXiv 2611.01736) | persistent env; model+harness self-editing under Host Controller | model+harness | benchmark-dependent | yes (Self) | gains coexist with regressions (GPQA up, SimpleQA down) | AB |
| Darwin Gödel Machine (arXiv 2505.22954, Sakana) | FM open-ended self-modification of its own codebase | coding agent (prompt/workflow) | coding benchmarks | claimed | coding-only; **reward hacking documented**; 2 wk/run, below SOTA | FT |
| AI4AI-Bench (arXiv 2608.20318) | benchmark of algorithmic-design RSI | training algorithm | frozen hidden evaluator | n/a (measurement) | n/a; best agent 0.250/1.0; 124/290 below baseline | FT |
| Absolute Zero / AZR (arXiv 2505.03335) | self-play; proposer+solver; code executor as unified verifier; learnability reward | reasoning | code executor (deterministic) | — | SOTA on coding/math vs in-domain human data | FT |
| SEAL (arXiv 2506.10943) | self-edits (LoRA) + RL over edit policy | own weights | downstream task accuracy | no | in-distribution only; catastrophic forgetting; ~30-45s/edit | FT |
| Self-Rewarding LMs (Yuan 2024); SRO fragility (arXiv 2611.28582) | LLM-as-judge rewards its own outputs; iterative DPO | own weights | self-judge | no (hits ceiling) | collapse under prompt attacks; **frozen-judge control shows evaluator co-evolution amplifies corruption** | FT |
| "Can LRMs Self-Train?" (arXiv 2505.21444, KAIST) | self-training w/ majority-vote self-reward | own weights | self-consistency | no | sudden **reward hacking → collapse** | FT |
| Mind the Gap (ICLR 2025, Song et al.) | verify → filter → distill | own weights | self-verification | no | possible, governed by generation-verification gap | AB |
| RSI meta-analysis (arXiv 2612.14864, Dec 2026) | 55 studies / 720 series pooled | weights | verifiable benchmarks | n/a | multi-round +0.35 log odds; **first round dominates; no compounding; few compute-matched controls** | FT |
| Statistical limits (arXiv 2510.04399) | theory: PAC boundary preserved iff reachable family capacity-bounded; Two-Gate guardrail | any self-modifying policy | — | n/a | — | AB |
| Zenil (2025) | theory: closed-loop self-training collapses iff external signal α→0 | — | — | n/a | conditional, not universal | FT |

## 2. The load-bearing fact of the entire field

Every credible, reproducible result shares one ingredient: **an external, machine-gradeable verifier that the improver cannot edit and does not see at selection time**.
- AlphaEvolve: user-written `evaluate()`. AIDE²: private grade decoupled from inner-loop reward. RRSI: deterministic testbenches + leakage screen. AZR: code executor. DGM: the absence of this is *why* it reward-hacked.
- The mirror image: systems whose evaluator is *co-evolved with the improver* (self-rewarding LMs, self-training) collapse. The SRO paper quantifies the phase transition (self-reward fidelity), and its frozen-judge control shows co-evolving the evaluator *amplifies* label corruption ~12.8 points.
- The meta-analysis (Dec 2026) settles the compounding question for weight-updating loops: gains are first-round, increments shrink, no acceleration, and almost no study uses compute-matched controls.

**Consequence:** "improving the evaluator" (the third objective in PROJECT SINGULARITY Ω) is not a bonus — it is the difference between the systems that worked and the systems that collapsed. And the failure mode is *not* that a bad evaluator rejects good improvements; it is that an *editable or co-trained* evaluator gets hacked.

## 3. CAIN-42's current position (from filesystem inspection, 17 Dec)

- Frozen KSR-81R micro-IR program-search engine; RSI-SO/HO lineage; IMPROVER-1/2; superorganism v6–v15.
- **GENESIS_BASELINE_001**: reproduced the predecessor; found the SO-2 held-out gain sits on 3 tasks that run the *same function* as development tasks, and that the "invention" families were a **search prior** (pre-written), not a new expressible capability.
- **GENESIS-INF-1** (frozen, running): inventor learns a prior (feature counts of its own verified inventions) G0→G1→G2; tests transfer to unseen functions + cheaper verified invention. Dual independent scorers, drand seeds, two-way bootstrap, separate intelligence/improver axes.
- **Standalone verifier** (stdlib-only, zero CAIN imports): integrity + tamper suite (21/21) + independent recomputation of published contrasts. Unified ledger (27 studies / 69 effects). Gates: G0 partial, G1–G6 not awarded.

Where CAIN is genuinely ahead of most of the frontier: cheap deterministic engines → can afford the *many seeds* and *compute-matched controls* that the LM-based RSI literature cannot. Its verifier/tamper suite is closer to AI4AI-Bench's "frozen hidden evaluator" discipline than most published systems.

## 4. Gap analysis — what CAIN has NOT yet tested

1. **Improver-edits-improver is untested.** INF-1's improver learns a *prior over a fixed enumeration order*. AlphaEvolve/AIDE²/HGM have the improver *edit the search algorithm itself*. CAIN has not run the experiment: can the improver change the inventor's grammar/combinators and have that change survive independent evaluation? This is the frontier's actual second-order result and CAIN lacks it.
2. **Swap test, not lineage.** CAIN's own literature note (Chen/Zhu/Zheng 2026, arXiv 2610.27610) already flagged this. INF-1's G2−G1 compares *two lineages that drifted*, not one frozen parent state handed to two improvers. A second-order claim requires the swap test.
3. **Evaluator-fidelity-under-optimization is unmeasured.** The verifier catches *tampering after the fact*. CAIN has not measured whether its improver, run long enough against an editable/visible scorer, *degrades that scorer's fidelity* (an SRF-style diagnostic). The tamper suite tests an attacker; it does not yet test whether the improver *becomes* an attacker.
4. **No "no held-out regression" acceptance criterion.** RRSI's decisive result is that regularized evolution is the only variant with zero held-out regressions. RSI-Env shows unregularized gains come with regressions. CAIN's gate rules require a *positive* improvement but do not yet require *no regression* on a protected set.
5. **Break-even of learning is CAIN's most open, least-crowded question.** INF-1 §7 already includes a break-even line. No frontier study I found measures when building an inherited library/prune repays its own learning cost. CAIN's cheap engines can answer this cleanly.
6. **OOD transfer is claimed but not separated from in-family reach.** AI4AI-Bench and the CAIN baseline both show gains concentrate in-distribution; only AIDE² (WeatherBench 2) and RRSI show credible OOD survival. CAIN's near/far labels in INF-1 are a start but not a protected OOD *acceptance* test.

## 5. Engineering priorities (ranked; each is falsifiable)

1. **Swap test for the improver** (G2/G1 from one frozen parent state, matched budget, many seeds). Prerequisite for any Gate 2 claim. Cheap on CAIN's engines.
2. **Evaluator-fidelity monitor**: run the improver against a *visible* scorer and against a *frozen* scorer, and measure drift in scorer−ground-truth agreement (an SRF analogue). One negative control: confirm the improver does not learn to game its own scorer.
3. **Protected-set no-regression gate**: add "no regression on the held-out set beyond the noise band" to the acceptance rule (RRSI-style stability floor), using the development-variance noise estimate CAIN already has.
4. **Break-even of learning** as a primary reported metric (already in INF-1 §7; make it a first-class result, not a footnote).
5. **Improver-edits-inventor experiment** (AlphaEvolve-style): let the improver mutate the inventor's grammar/combinators against a machine-gradeable gate, with the same external-verifier + held-out discipline. This is the only path to a genuine second-order claim CAIN can make.

## 6. Sources (arXiv id)

2506.13131 (AlphaEvolve) · 2609.26457 (AIDE²) · 2609.24972 (RRSI) · 2510.21614 (HGM) · 2611.01736 (RSI-Env) ·
2505.22954 (DGM) · 2608.20318 (AI4AI-Bench) · 2505.03335 (Absolute Zero) · 2506.10943 (SEAL) · 2611.28582 (SRO fragility) ·
2505.21444 (self-train collapse) · 2502.13138 (AIDE) · 2612.14864 (RSI meta-analysis) · 2510.04399 (statistical limits) ·
2505.13445 (RISE) · 2608.26582 (J-Zero) · 2609.26457-referenced swap-test lit: 2610.27610, 2612.18769, 2612.16674, 2609.26457.

Independent external replications of CAIN-42's own RSI work: **0** (verified count).

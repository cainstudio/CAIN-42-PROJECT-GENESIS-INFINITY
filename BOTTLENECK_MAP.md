# GENESIS Stage 1 — causal bottleneck map (from GENESIS_BASELINE_001)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Each row gives the evidence, the competing explanations, a hypothesis that can be falsified, and the cheapest decisive test. "Post hoc" marks analyses made after the results were known: they suggest a cause but do not prove one.

## A. Primitive invention depends on predefined mechanisms

- **Evidence (code).** `inventor_v5.synthesize` enumerates `ext3.window_span_space` and `latch_space`, and `synthesize_v6` enumerates `window_kth_space`. All three are program spaces written by hand. "Invention" means unlocking one of them once a hand-chosen development task has failed in 2 (V5) or 3 (V6) generations. `runner.py` adds `nb_dev_window_span` to every generation's discovery set. The preregistration discloses that the families were designed from development seeds.
- **Evidence (data).** README entries NOVEL_CLASS_LIMIT (0.0000 on 8 new function classes) and ATOM_TRANSFER_FAIL (−0.0073 on leave-one-domain-out).
- **Evidence (new, tested).** WINDOW_SPAN and LATCH_TRANSITIONS were already expressible in the frozen V0 micro-IR as depth-3 compositions, solving 20 of 20 seeds (`stage2/expressible.py`). The hand families shortened the search. They did not extend what can be expressed. WINDOW_KTH has no V0 program found yet.
- **Competing explanations.** (1) Mechanism-limited: nothing in the code can create a family. (2) Budget-limited: a general search would find the families with more operations.
- **Hypothesis.** A generic program-space generator (grammar over the existing reducers and state updates, no family names) with the same 400-op budget unlocks nothing on window_span and window_kth.
- **Cheapest decisive test.** Swap `ext3.*_space` for a generic enumerator at equal ops, change nothing else, rerun SO-2 dev seeds. If it unlocks at a rate within 0.1 of the hand families, explanation (2) holds.

## B. Deeper composition sometimes adds compute and no capability

- **Evidence.** Graph-composition suite 0.6875 at 4.3M ops per seed. Staged search: 0.625 at 570× fewer ops. Staged v2: 0.7917 at 430× fewer ops. Leave-one-lever-out: two-stage −0.566, beam −0.359, three-stage only −0.104.
- **Competing explanations.** (1) Gains come from the right construct in the grammar, not from depth. (2) Depth helps, but unpruned search spends the budget on duplicate programs.
- **Hypothesis.** At a fixed op budget, solve depends on whether the needed construct exists (e.g. `g*(h−1)`, `EQ`), not on depth.
- **Cheapest decisive test.** A 2×2 on the graph suite: depth {2, 3} × construct {absent, present}, equal ops, 8 seeds.

## C. Static configurations beat learned selectors

- **Evidence.** The bundle selector scored −0.0892 v the static all-lever engine (0/24 wins). Six selector variants all stayed below 0.90 (selector line closed). Leave-one-lever-out shows the three composition levers are complementary.
- **Explanation, supported by the data.** Choosing levers one at a time from small probes cannot find a set whose value appears only when all its members are present. About 22 visible examples are too few to rank the candidates.
- **Cheapest decisive test.** Already answered: the selector line is closed. Do not reopen it without either more than 22 examples or a bundle-level search.

## D. Level 5 did not improve on Level 4

- **Evidence (new, per-seed).** In RSI-HO-5, Level 5 and Level 4 have identical solve, per-domain scores and lever counts on all 24 seeds. Level 5 costs +49 ops a seed. Three of the four Level 5 outer rules select the same Level 4 mechanism. The training board is tied (M1 = M2 = 0.675). The graph and dynamic folds sit at 0.55 for every L3 and L4 candidate.
- **Explanation.** Level 5 had no freedom left that changes behaviour. It chose among candidates that act identically, and a shared ceiling from the lever catalogue capped every level.
- **Hypothesis.** A higher level can help only if the candidates below it differ in behaviour on held-out folds.
- **Cheapest decisive test.** Before any higher-order study, measure **headroom**: the spread of outcomes across the candidates the upper level can choose between. If the best and worst differ by less than the effect size you want to detect, do not run the study. This costs nothing beyond existing rows.

## E. Third-order trigger selection failed (RSI-SO-3)

- **Evidence (new).** The pilot chose the trigger by `gain` (last generation minus generation 1). Fixed trigger 3 unlocks later, so it has a lower generation-1 score and a larger apparent "gain". The pilot picked trigger 3 in 18 of 24 seeds and trigger 2 in the other 6. Yet every trigger ends at the same final solve (0.871–0.894), and the pilot costs ~94k ops a seed.
- **Explanation.** (1) Wrong proxy: gain rewards delaying invention. (2) No headroom: the trigger does not change the final outcome, so there was nothing to select.
- **Hypothesis.** Even with a correct proxy (final solve per op), adaptive trigger selection cannot beat a fixed trigger by the 0.03 SESOI, because the fixed arms differ by at most 0.015.
- **Cheapest decisive test.** Zero-cost: the spread across fixed arms in existing rows already rules out an effect of at least 0.03 (max − min = 0.0076 on set A and 0.0151 on set B). Third-order work needs a mechanism whose settings change final capability.

## F. Architecture selection struggles under noisy discovery

- **Evidence.** RSI-SO-3 pilot gains are 0, 0.091 or 0.364 from 11 tasks, so a single task flips the ranking. IMPROVER-1 (17 Dec): selection keeps candidates that are good at improving solvers. That skill correlates only about +0.3 with improving improvers, and one upgrade is mostly luck.
- **Hypothesis.** Selection error is driven by the size of the evaluation set: doubling the pilot tasks halves the number of wrong picks.
- **Cheapest decisive test.** Bootstrap the existing pilot rows to estimate how often the pilot ranking matches the full-run ranking at 11, 22 and 44 tasks.

## G. Which discoveries transfer to unseen families

- **Evidence (new, per-task).** P1's +0.2318 comes entirely from three held-out tasks that are twins of development tasks. The other 8 held-out tasks change by 0 to −0.20. ATOM_TRANSFER_FAIL and the leave-one-domain-out folds (graph and dynamic 0.55) agree.
- **Stronger (code).** Those three held-out tasks run the **same function** as their development twins. The original contamination audit checked IDs only.
- **Conclusion.** Transfer is shown within family (dev twin → held-out twin) and is not shown across families.
- **Cheapest decisive test.** Report every future gain per task family, and pre-register a held-out set with **no** development twin.

## H. What explains the apparent improvements

| Effect | Best-supported source |
|---|---|
| SO-2 P1/P2 (+0.22–0.23) | reachability on 3 functions also used in development: hand-written families make depth-3 programs (2 of 3 already expressible in V0) findable within budget (A, G) |
| SO-2 P3/P4 (+0.43) | the controls lack the families and use 1.6× more ops; compute does not explain the gap |
| SO-4 final (+0.25–0.33) | inheritance of those families: the successor is better from generation 1, and gain within a run is ≈ 0 |
| SO-2 S3/S4 (≈ 0) | failure memory and meta-diagnosis do nothing measurable |
| L4 − L3 (+0.117) | real selection gain on the training folds; L5 adds nothing (D) |

**Algorithmic invention in the strong sense (a new, reusable algorithm that was not written in advance) has not been shown by this baseline.** That is the target for Stage 2. Selection bias is not indicated: seeds came from drand, n was fixed, and there were no exclusions.

## What this means for G1

1. Any G1 claim must use a held-out set with no development twin, and report results per family.
2. A higher-order study runs only after a headroom check (D, E).
3. The first Stage 2 test is the A test: generic generator v hand families at equal ops. It is cheap, it reuses the SO-2 code, and it answers whether "invention" here can exist without hand-written families.
4. Improver-level evidence after the baseline already exists in IMPROVER-1 (17 Dec, published): the evolved improver was better at improving solvers (C1, S1, S2 supported). The improver-improves-improver test (P1) missed its mark, and self-editing was not shown to be the cause. IMPROVER-2 is run by the campaign session. This study does not repeat it.

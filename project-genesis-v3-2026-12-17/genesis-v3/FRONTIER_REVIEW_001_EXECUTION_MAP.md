# FRONTIER_REVIEW_001 — EXECUTION MAP (17 Dec 2026)

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

This maps `rsi-frontier-review-20261217/FRONTIER_REVIEW_001.md` (the canonical frontier review; preserved unchanged) to concrete CAIN work. It translates §5's five priorities into experiments, and records the outcome of actually attempting the first one.

## 1. Traceability: review finding → CAIN mechanism → status

| Review finding (§) | CAIN mechanism | Status (17 Dec) |
|---|---|---|
| §2 load-bearing fact: external, machine-gradeable verifier the improver cannot edit | fail-closed gate, frozen hashes, drand seeds, function-level contamination audit | **Exists, strong** |
| §3 CAIN ahead on cheap deterministic engines → many seeds, compute-matched controls | C++ improver engine (`improver2/v2`) | **Exists** |
| §4.1 Improver-edits-improver untested | INF-1 learns a prior over fixed enumeration; not grammar/combinator editing | **Not built** |
| §4.2 Swap test, not lineage drift | IMPROVER-2 Part 3 (lineage) | **Built; null — see below** |
| §4.3 Evaluator fidelity under optimization unmeasured | tamper suite tests an *attacker*, not the improver *becoming* one | **Not built** |
| §4.4 No "no held-out regression" acceptance criterion | gate requires positive gain, not zero regression | **Not built** |
| §4.5 Break-even of learning is the least-crowded open question | INF-1 §7 has a break-even line | **Partially built** |

## 2. The five experiments (FRONTIER_REVIEW_001 §5) → concrete spec

| # | Experiment | Question | Success metric (preregistrable) | Today's status |
|---|---|---|---|---|
| E1 | Improver swap test | Does I1 (improved algorithm) produce better successors than I0 (original) from the same frozen parent, matched budget? | B−A protected gain > 0, CI low > 0, sign p < 0.05, no regression | **IMPLEMENTED + RUN — BLOCKED by substrate (see §3)** |
| E2 | Evaluator-fidelity monitor | Does optimization against a visible scorer inflate score vs a frozen scorer? | drift in (scorer−ground-truth) agreement ≤ noise band | Not built |
| E3 | Protected no-regression gate | Do successors avoid regressing held-out tasks? | share of seeds with protected regression ≤ prereg threshold | Partially in E1 output (regression share reported) |
| E4 | Break-even of learning | Does learning repay its own cost? | cost-per-verified-gain, break-even tasks | Partially in E1 output (meta cost vs gain) |
| E5 | Improver-edits-inventor | Can the improver modify the inventor's grammar/combinators and survive eval? | modified inventor solves what the original cannot, held-out | Not built |

## 3. E1 executed — and the precise blocker found

E1 was implemented (`exp1_swap/swap_test.cpp`, frozen parent P0, arms A=I0(M) / B=HAND(M) / C=I0(2M) / R0=parent, common random numbers, protected eval on domains 3/4). A signal diagnostic (`exp1_swap/diag.cpp` → `DIAGNOSTIC_SIGNAL.txt`) was run first and is decisive:

1. **The frozen parent P0 has exactly 0.0 solver gain on every domain** (mean over 40 worlds each). P0 is a non-functional improver: its policy (`ANY/TWEAK1/EVAL`, keep-cap 2) produces no held-out improvement.
2. **I0 and HAND have small but real gains** (d0: +0.13 vs +0.23; d3: +0.46 vs +0.55; d4: +0.67 vs +0.67). A gradient P0 → I0 → HAND *exists*.
3. **The meta layer cannot climb that gradient.** `improve(I0, Meta(P0), M)` returns P0 **unchanged** at M = 50, 200, 500. `improve(HAND, Meta(P0), M)` changes at most one slot (`rank(0.33)`) at M ≥ 200, with no measurable effect on gain.
4. **The meta objective is degenerate at the parent:** `episode(P0, dev_world)` = 0.0 on all 20 sampled dev worlds, so the meta-search sees a flat zero landscape wherever it starts and has no direction to follow.

**Conclusion (honest, fail-closed):** the swap test as specified cannot yield a positive result *in this representation*, not because I1 ≈ I0, but because the "improve an improver" objective has no measurable headroom from the chosen parent at feasible budgets. This is the *same root cause* as IMPROVER-2's null (17 Dec), now localized precisely: **the improver representation (a 22-number numeric policy over a 1-episode meta objective) has no selectable gradient at the meta level.**

## 4. What this means for the program (priorities, in order)

1. **P0 — fix the substrate before re-running E1.** The meta objective must be given (a) variance reduction (average K episodes per meta-eval with common random numbers), and (b) a parent with actual headroom (e.g. start the meta from a *solver* improvement problem family where HAND reliably beats I0, and let the improver's representation be rich enough to move). Until `episode(parent, dev)` is non-degenerate with a gradient, no swap test can be decisive.
2. **P1 — E2 (evaluator fidelity)** is cheap and does NOT depend on the meta gradient: run I0/HAND against a visible dev scorer vs a frozen scorer and measure scorer−ground-truth drift. This can proceed now.
3. **P2 — E3/E4** fold into E1 once the substrate is fixed (regression share and break-even are already computed in `swap_test.cpp` output).
4. **P3 — E5 (improver-edits-inventor)** requires E1's substrate first; a modified inventor is only measurable if invention has a verifiable gradient.

## 5. Disclosure

Nothing in this document claims Level 1–7 of the acceptance criteria. Level 1 (causal improver improvement) is **not established** and is **blocked** on the substrate issue above, which is itself a reproducible negative result. The remaining work is engineering a lower-noise meta objective, not more of the same experiment.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

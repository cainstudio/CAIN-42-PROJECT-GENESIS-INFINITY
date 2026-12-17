# GENESIS V4 evidence — 17 Dec 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

Four self-contained pieces of evidence produced on the CAIN-42 server (internal work, one opencode session
plus concurrent sessions; not an external replication).

## 1. Improver swap test (real micro-IR) — `improver-swap-test/`

Frozen inventor + held-out tasks, 4 arms (I0 / learned-prior I1 / shuffled-prior / compute-matched), 20 dev seeds.
**Result:** the learned prior makes verified invention ~7.5× cheaper (E, p=0.031) but does **not** measurably
improve reach (D1, p=0.353), and its content is indistinguishable from a shuffled prior (D2). **No Level 1
improver improvement is established.** See `SWAP_FINAL_RESULTS.md`.

## 2. Evaluator fidelity (micro-IR) — `evaluator-fidelity-microir/`

Split-hiding test on the real frozen gate. A train-only scorer inflates apparent success (86% of "solves" false)
and a no-check scorer is 100% exploitable; test-hiding (PROXY) showed zero inflation, and an independent
re-implementation agreed with `ops.evaluate` on every cell. Pilot (2 seeds). See `EVALUATOR_FIDELITY_RESULTS.md`.

## 3. Substrate headroom (C++ toy) — `substrate-headroom/`

Diagnosed the toy swap-test's flat-objective failure: the frozen parent `P0` has episode 0.0000 everywhere
(confirmed). Re-parenting onto a non-degenerate parent restores a gradient, but the toy's meta-improvers still
return no-op — a **reachability gap** (local operators can't reach the better `HAND` improver that exists in the
space), mirroring the real micro-IR bottleneck A. See `SUBSTRATE_FAILURE_ANALYSIS.md`, `HEADROOM_RESULTS.md`,
`TOY_SWAP_REPAIR_RESULT.md`.

## 4. RSI frontier review — `rsi-frontier-review/`

Source-linked review of ~20 RSI systems (AlphaEvolve, AIDE², RRSI, HGM, DGM, AZR, SEAL, self-rewarding LMs, the
Dec-2026 meta-analysis, …). Load-bearing finding: every credible result is anchored by an external machine-gradeable
verifier the improver cannot edit or see; co-evolved/editable evaluators collapse.

## Status declarations

These are development-seed pilots and synthetic methodology checks. **They establish no Genesis promotion level.**
The frozen INF-1 held-out run (drand round 6736165) is a separate experiment whose verdict is decided by its own
scorers, not here.

# SCIENTIFIC VERDICT — Project Genesis (17 Dec 2026, interim)

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

This is the consolidated, evidence-based verdict across the work produced this session. It states what is established, what is not, and what remains open.

## What is established (measured, reproducible)

1. **Evaluator fidelity matters and visible scorers get hacked.** In a controlled optimizer-vs-scorer test, optimizing against a visible/vulnerable scorer produced 100% reward hacking (score inflation exactly equal to the shortcut strength: +0.256 / +1.494) while true capability gain stayed identical (+0.12) and protected/frozen scorers showed zero inflation. (`evaluator-fidelity-20261217/`)
2. **The earlier "zero headroom" was a degenerate parent, not a flat substrate.** Re-parenting to a functional improver reveals a real gradient (I0 → HAND ≈ +9pp dev / +3.6pp protected). (`SUBSTRATE_FAILURE_ANALYSIS.md`, `HEADROOM_READINESS_REPORT.md`)
3. **Improver-improves-improver is NOT established in the toy substrate.** Local meta-search: null (−0.14pp). Population/crossover search: no improvement at feasible budgets. The only reliable gain came from **more solver compute** (+1.2pp, p=0.03), not improved machinery. (`META_IMPROVEMENT_RESULTS.md`, `REACHABILITY_GAP_ANALYSIS.md`)
4. **The reachability gap is a search/budget + noise problem, not a representation problem.** The better improver is expressible (in the search space) but not autonomously reachable by the searches tested.

## What is NOT established

- **Level 1 (improver improvement):** not established in either substrate so far.
- **Level 2–4 (coordinated inventor, recursive improver, generational transfer):** not established.
- **Generational compounding:** not established; the one measured multi-iteration effect (compute control) was *not* recursion.
- **Any autonomous discovery of a better improvement algorithm:** none observed. HAND was hand-designed; no meta-improver reproduced it.

## What remains open (the decisive path)

The **real micro-IR inventor swap test** (`improver-swap-test-20261217/`) — the only substrate with a verified search space and a known real gradient — is running under its frozen preregistration. Its D1/D2/D3/E outcome, scored by the original stdlib-only `swap_score.py`, is the load-bearing result for any Level-1 claim. This verdict is interim until that experiment completes and is scored.

## Disclosure (unchanged)

`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

A cryptographic seal proves an artifact is unchanged; it does not prove a scientific conclusion is true. Nothing above is an external replication.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

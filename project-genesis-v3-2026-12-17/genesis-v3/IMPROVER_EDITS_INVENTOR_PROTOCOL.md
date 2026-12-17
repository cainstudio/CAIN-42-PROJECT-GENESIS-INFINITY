# EXPERIMENT 5 — IMPROVER-EDITS-INVENTOR — PREREGISTRATION

**Project Genesis V3 · Mission 6 · 17 December 2026**
**Status: PREREGISTERED** (protocol frozen; not yet run).
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

## 1. Motivation (from the frontier review §4.1, §5.5)

INF-1's improver learns a **prior over a fixed enumeration order** — it gets better at *selecting
known strategies*. The frontier's actual second-order result (AlphaEvolve 2506.13131, AIDE²
2609.26457, HGM 2510.21614) is the improver **editing the search algorithm itself**. This is the
only path to a genuine second-order claim CAIN can make, and it is currently untested.

## 2. Question

Can the improver modify the inventor's grammar/combinators (the machinery that *discovers*
algorithms), and does the modified inventor discover solutions the original inventor cannot
reliably discover — as judged by independent, machine-gradeable gates?

## 3. Key distinction (the point of the experiment)

A system that gets better at **selecting known algorithms** has not invented a better
**algorithm-discovery process**. This experiment separates the two:

- **Selection baseline:** improver reorders a fixed search space (INF-1's prior). — already tested.
- **Invention under test:** improver mutates the search space itself (grammar, combinators,
  iteration depth, pruning rules) and the mutation survives independent evaluation.

## 4. Design

1. **Immutable baselines** (hash-pinned): the frozen V0 micro-IR + inventor, the fixed learning rule.
2. **Candidate proposals:** improvers may propose edits to their own discovery/invention machinery
   (search operators, hypothesis generators, novelty heuristics, search-space pruning/expansion).
3. **Isolation:** every proposed edit runs inside a resource-bounded, sandboxed environment.
4. **Gate:** a candidate edit is accepted only if the modified inventor (a) passes the fail-closed
   external verifier, and (b) discovers solutions on independent held-out tasks that the original
   inventor cannot reach within a matched budget.
5. **Controls:** matched compute, frozen parent, content-shuffled edit, compute-only arm.

## 5. Measures

- Discovery rate on unseen tasks (original vs edited inventor, matched budget).
- Novel solutions found that the original inventor cannot find.
- Cost per verified new discovery.
- Generalization to unfamiliar problems (no memorization of prior experiments).

## 6. Decision rule

"Improver invention" is supported only if the edited inventor reaches ≥ 1 held-out task that the
original inventor reaches on 0 of N seeds, under matched budget, and the independent scorer
reproduces it. A negative is published as a negative.

## 7. Status

PREREGISTERED. Depends on Experiment One establishing a non-degenerate invention objective first.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

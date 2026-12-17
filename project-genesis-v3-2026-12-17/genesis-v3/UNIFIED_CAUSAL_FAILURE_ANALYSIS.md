# UNIFIED CAUSAL FAILURE ANALYSIS — Project Genesis

**Project Genesis · Phase 1 deliverable · 17 December 2026**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

A forensic synthesis of every failure across the CAIN-42 recursive-improvement program, ordered so that
each failure's cause motivates the next experiment. This is a causal chain, not a list.

## 1. The experiments, in causal order

| # | Experiment | Mechanism tested | What changed | Solver improved? | Improvement machinery improved? | Survived matched compute? | Generalized? | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | C++ toy swap | meta-improver edits a 22-number policy | parent P0 → successor | no (P0 gain = 0) | no | n/a | no | **BLOCKED — flat objective** |
| 2 | Headroom repair (re-parent) | same, non-degenerate parent | random-search parent → hill-climb | yes (+0.018 headroom) | n/a (not measured) | yes | yes (reseed) | **substrate fixed** |
| 3 | Reachability (HAND target) | local mutation / population / crossover toward HAND | I0 → HAND | HAND is better | **no — not reachable** | no | no | **reachability gap** |
| 4 | Micro-IR swap (real) | learned prior P1 reorders fixed enumeration | I0 → I1(prior) | no beyond one task | no | D3 fails | no | **D1/D2/D3 FAIL** |
| 5 | Evaluator fidelity | optimization vs visible/vulnerable scorer | protected vs visible | n/a | n/a | n/a | n/a | **visible hacked, protected safe** |
| 6 | IMPROVER-2 (earlier) | self-directed meta | — | no | no (null) | no | no | **null (meta-eval noise)** |
| 7 | External meta-analysis (2612.14864) | 55 studies pooled | weights | first round only | no compounding | few controls | no | **first-round dominance** |

## 2. The causal chain

1. **Flat objective (Exp 1).** A parent with zero gain makes the meta-objective zero at its origin; no
   improver can climb a flat landscape. *Cause: degenerate parent + single-episode noisy meta-eval.*
2. **Substrate repair (Exp 2).** Re-parenting with a principled weakness restores a nonzero gradient.
   *Lesson: headroom is a precondition, not a result.*
3. **Reachability gap (Exp 3).** With a gradient present, a better improver (HAND) is *expressible* in
   the representation but *not discoverable* by the local mutation / population / crossover operators at
   feasible budget. *Cause: the discovery operators cannot construct coordinated structural changes.*
4. **Content-independent reordering (Exp 4).** The real inventor's learned prior is indistinguishable
   from a shuffled prior (D2 = 0.0) and its only reach effect is one task's reordering (E passes but is
   also content-independent). *This is the same failure as Exp 3 in a different guise: the "improver"
   changes order, not structure.*
5. **Evaluator (Exp 5).** Confirms the frontier's load-bearing fact and validates CAIN's protected gate.
   *Not a failure; a guardrail that must be preserved in any successor experiment.*

## 3. Assumptions contradicted vs untested

**Contradicted by evidence:**
- "Learning a prior over a fixed enumeration improves the improver" — **false** (D2 null; shuffling changes nothing).
- "Local parameter mutation can reach a better improver" — **false** (Exp 3 reachability gap).
- "More meta-compute alone yields improvement" — **false** (compute-matched controls null; meta-analysis).
- "Population/crossover search suffices at feasible budgets" — **false** (Exp 3).

**Untested (the open frontier):**
- "An improver that makes **structural edits to its own search/invention algorithm** (add/remove/reorder
  operators as a program, not parameters) can discover a better improver." This is the frontier's actual
  second-order result (AlphaEvolve edits code; AIDE² rewrites the inner agent; HGM tree-searches
  self-modifications). CAIN has **not** run it. `SELFMOD-1` is the design for exactly this.

## 4. The single unresolved bottleneck

**Expressibility ≠ reachability.** The better improver exists in the representation, but no tested
discovery mechanism can construct it. Order-changing (INF-1) and parameter-mutation (toy) are both
*insufficient*; the missing mechanism is **structural self-modification** of the improvement algorithm
itself, with the modification machinery written in the same language it modifies (so it can, in
principle, be improved recursively).

## 5. What the next experiment must therefore do

1. Make the improvement machinery an **executable strategy program** the improver rewrites (structural
   edits: insert/delete/reorder phases, change budget shares, replace order keys and prune rules).
2. Give the improver a **diagnose → propose → test → accept** loop over its own structure, paid in the
   same op unit.
3. Hold arms for frozen / self-modify / random-edit / extra-search / memory-only / human / best-static /
   shuffled controls, equal total ops **including the cost of self-modification**.
4. Use a **new sealed held-out set** (INF-1's is no longer untouched) and an independent scorer.
5. Report two axes separately: solver capability and improvement-machinery capability.

This is `SELFMOD-1` (owner session 46911a, design in `selfmod/SELF_MODIFICATION_DESIGN.md`). It is the
first experiment in the program that targets the *structural* second-order claim directly, rather than
recycling order-changes or parameter-mutation.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

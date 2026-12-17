# IMPROVER-EDITS-INVENTOR — DESIGN (Mission 6)

**Project Genesis V4 · 17 December 2026**
**Status: DESIGN** (architecture only; no modification of the frozen inventor used in Experiment One).
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

## 1. The fixed assumptions in the current inventor (the surface this experiment edits)

From `inf1/inventor.py` (frozen; unchanged here):

| Fixed component | Current value |
|---|---|
| Single-stage space | `IR.enumerate_single_stage_space(domain, "list")` (frozen V0 micro-IR) |
| Head inits | `HEAD_INITS = ("const_0", "first_x")` |
| Head emits | `HEAD_EMITS = ("last", "max_vec", "min_vec", "sum_vec")` |
| Step templates | `IR.SEQ_STEP_TEMPLATES` |
| Nesting rule | depth 2 (single-stage + head), depth 3 (diff of two vectors + head) |
| Pruning | observational equivalence on train inputs |
| Ordering | fixed enumeration, reordered by the learned prior |
| Acceptance | fail-closed gate `ops.evaluate` |

The prior (INF-1) only reorders this fixed machinery. It does **not** change the machinery.

## 2. What the improver may propose to edit

A candidate edit is a small, typed patch to the inventor, drawn from a bounded set:

1. **Hypothesis generation** — add/remove a head init or emit; add a step template.
2. **Search ordering** — a new ordering key (not just feature counts).
3. **Search-space exploration** — add a new nesting depth or combiner.
4. **Candidate construction** — a new composition rule (e.g., a third stage).
5. **Invention selection** — a new novelty/quality filter.
6. **Experiment allocation** — a budget-splitting rule across depths.

## 3. Rules (all enforced)

- **Immutable baseline:** the frozen inventor is the control; edits run against a copy.
- **Isolated execution:** each edit runs in a resource-bounded sandbox (ops + wall budget).
- **Resource limits:** same budget as the baseline per task.
- **Protected evaluation:** acceptance uses the fail-closed gate + held-out tasks the edit never sees.
- **Reproducible seeds:** preregistered.
- **Explicit comparison:** edited inventor vs baseline inventor, matched budget, many seeds.

## 4. Success criterion (do not loosen)

The edited inventor is a success only if it **discovers independently verified useful solutions
unavailable to the baseline under matched conditions** (≥ 1 held-out task solved by the edit on all N
seeds and 0/N by the baseline, verified by the independent scorer). A search-order win is *not*
invention. A negative is published as a negative.

## 5. Status

DESIGN. Implementation is a separate branch; the frozen inventor used in Experiment One is untouched.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

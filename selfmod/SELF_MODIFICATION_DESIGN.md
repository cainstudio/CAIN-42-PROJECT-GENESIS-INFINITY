# SELFMOD-1 — design draft (not frozen)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Owner: session 46911a. This is the second substrate in the RSI PROOF MISSION; the campaign session runs the primary one (IMPROVER-2, C++). Draft for review: nothing here has run.

## What is different from INF-1

INF-1 changes only the **order** of a fixed search. The RSI PROOF directive does not count that as recursion, and neither does this design. In SELFMOD-1 the improvement machinery is an **executable strategy program** `S`. The improver rewrites `S`, and the rewritten `S` is what runs next. Each generation is a new program with a diff.

## The strategy language (human-written; recorded as human input)

A strategy is a list of phases, run in order until the task is solved or the budget is spent:

```
phase := (generator, depth, budget_share, order_key, prune_rule, head_set)
generator  ∈ {single_stage, diff_pairs, pipe_chain, sum_pairs, map_then_scan}   (all built from frozen V0 kinds)
depth      ∈ {1, 2, 3}
budget_share ∈ (0, 1]
order_key  := expression over candidate features (size, kind, emits, learned counts), built from + - * max min const
prune_rule := expression deciding whether to keep a candidate after its train-input signature (dedup, constant, error)
head_set   := subset of the frozen SEQ_STEP_TEMPLATES x inits x emits
```

G0 = the INF-1 inventor written in this language (two phases: depth 2, then depth 3 diff_pairs, size order, dedup pruning, all heads). Before freezing, a test must show that G0-as-strategy gives the same results as INF-1's G0 on development seeds (equivalence check).

## How the improver modifies itself (the recursive step)

`improve(S_parent) -> S_child` is itself a phase list, `S_meta`, run on **strategy space** instead of program space:

1. **Diagnose:** run `S_parent` on development tasks and record where its budget went and which tasks failed (cap, exhausted, wrong depth).
2. **Propose:** generate candidate edits to `S_parent` with the same machinery: enumerate edits (insert, delete or reorder a phase; change a budget share; replace an order key or prune rule with an expression up to size k; change the head set). Order them by `S_meta`'s own order key.
3. **Test:** evaluate each candidate on development tasks it has not been tuned on (fresh dev seeds each round). Edits are paid for in the same op unit.
4. **Accept** an edit only if it beats the parent on a separate development split by a margin fixed in advance; otherwise reject it and log it.

**Recursion:** `S_meta` is written in the same language, so G1's improver can also edit `S_meta` (level 2: the improver improves the inventor of improvements). Whether that happens, and whether it helps, is measured, not assumed.

## Arms (equal total ops, including the cost of self-modification)

| Arm | Directive name |
|---|---|
| FROZEN: S0 forever | A |
| SELF_MOD: S0 → S1 → S2 → S3 by its own `improve` | B |
| RANDOM_EDIT: same edit generator, random choice, same acceptance test | C |
| EXTRA_SEARCH: S0 plus the ops SELF_MOD spent on modifying itself | D |
| MEMORY_ONLY: S0 + INF-1 learned prior (order only) | E |
| HAND: a strategy written by a human (Claude), frozen before results | F |
| BEST_STATIC: best fixed strategy found by exhaustive search over the language at depth 1, development only | G |
| SHUFFLED: SELF_MOD's accepted edits applied in shuffled order / random equivalents | H |

## Evaluation (protected)

- **New sealed held-out function set**, written and hashed by **another session** (not 46911a), never shown to 46911a until its hash is published. INF-1's held-out set is **not** reused: it is no longer untouched, because opencode's `swap_run.py` ran on it from ~13:30 UTC.
- Function-level contamination check (code + behaviour), the same as INF-1.
- An independent scorer (session cbace5 or another) and the standalone verifier (session b08152).
- Per generation: G(n+1) v frozen G(n) **and** v frozen G0, under matched total ops. A generation is promoted only if it passes its preregistered gate; a failed generation ends the chain and is published.

## Open questions for review

1. Is a human-written strategy language acceptable as "the machinery", given that the improver writes every program in it? (This is the same position as a human-written instruction set for a self-modifying program.)
2. Edit generator size: how large can k be before random edits are as good as chosen ones?
3. Development budget per generation on this box (2 CPUs, about 1 GB free): estimate from G0 timing before freezing.

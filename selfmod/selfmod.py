"""SELFMOD-1 self-modification engine.

improve(S_parent) -> S_child modifies the improvement machinery (a strategy
program) structurally: diagnose -> propose -> test -> accept, over the strategy
edit space defined below. Edits are structural (change generator, phase order,
budget share, order key, prune rule, head set), not parameter/ordering tweaks.

Cost model: every candidate strategy is scored by RUNNING it on development task
instances (same op unit as program execution). diagnose + all candidate tests are
the "self-modification cost", returned to the caller so arms can be matched on
total compute. The acceptance test compares the candidate against the parent on a
FRESH development seed split, not the diagnosis split.

Deterministic given (S_parent, task_ids, seeds, budgets, rng).

Human input (recorded): the edit space, the score/acceptance rules.
"""
from __future__ import annotations

import random
from dataclasses import replace

from cain.ksr81r import domains as D

from strategy_lang import (Phase, Strategy, GENERATORS, ORDER_KEYS, PRUNE_RULES,
                           HEAD_INITS, HEAD_EMITS, run_strategy, G0_STRATEGY)

SHARES = (0.5, 0.75)
HEAD_INITS_OPTIONS = (("const_0",), ("const_0", "first_x"))
HEAD_EMITS_OPTIONS = (("last",), ("last", "max_vec", "min_vec", "sum_vec"))


# ---------------------------------------------------------------------------
# Edit space
# ---------------------------------------------------------------------------

def propose_edits(S: Strategy) -> list[tuple]:
    """Enumerate all structural edits to S. Deterministic order."""
    edits: list[tuple] = []
    n = len(S)
    for i in range(n):
        for g in GENERATORS:
            if g != S[i].generator:
                edits.append(("set_generator", i, g))
    for i in range(n):
        for k in ORDER_KEYS:
            if k != S[i].order_key:
                edits.append(("set_order_key", i, k))
    for i in range(n):
        for r in PRUNE_RULES:
            if r != S[i].prune_rule:
                edits.append(("set_prune", i, r))
    for i in range(n):
        for sh in SHARES:
            if abs(sh - S[i].budget_share) > 1e-9:
                edits.append(("set_share", i, sh))
    for i in range(n):
        for inits in HEAD_INITS_OPTIONS:
            if tuple(S[i].head_inits) != inits:
                edits.append(("set_head_inits", i, inits))
        for emits in HEAD_EMITS_OPTIONS:
            if tuple(S[i].head_emits) != emits:
                edits.append(("set_head_emits", i, emits))
    for g in GENERATORS:
        edits.append(("insert_phase", g, "index", "dedup", HEAD_INITS, HEAD_EMITS))
    if n > 1:
        for i in range(n):
            edits.append(("delete_phase", i))
    for i in range(n - 1):
        edits.append(("swap_phases", i))
    return edits


def apply_edit(S: Strategy, edit: tuple) -> Strategy:
    tag = edit[0]
    S = list(S)
    if tag == "set_generator":
        _, i, g = edit
        S[i] = replace(S[i], generator=g)
    elif tag == "set_order_key":
        _, i, k = edit
        S[i] = replace(S[i], order_key=k)
    elif tag == "set_prune":
        _, i, r = edit
        S[i] = replace(S[i], prune_rule=r)
    elif tag == "set_share":
        _, i, sh = edit
        S[i] = replace(S[i], budget_share=sh)
    elif tag == "set_head_inits":
        _, i, inits = edit
        S[i] = replace(S[i], head_inits=tuple(inits))
    elif tag == "set_head_emits":
        _, i, emits = edit
        S[i] = replace(S[i], head_emits=tuple(emits))
    elif tag == "insert_phase":
        _, g, k, r, inits, emits = edit
        S.insert(0, Phase(g, depth=2, budget_share=1.0, order_key=k, prune_rule=r,
                          head_inits=tuple(inits), head_emits=tuple(emits)))
    elif tag == "delete_phase":
        S.pop(edit[1])
    elif tag == "swap_phases":
        i = edit[1]
        S[i], S[i + 1] = S[i + 1], S[i]
    else:
        raise ValueError(tag)
    return S


def edit_key(edit: tuple) -> str:
    return repr(edit)


# ---------------------------------------------------------------------------
# Scoring a strategy on development task instances
# ---------------------------------------------------------------------------

def score_strategy(S: Strategy, task_ids: list[str], seeds: list[int],
                   budget: int) -> tuple[int, int, list[dict]]:
    """Run S on each (task, seed); return (solved_count, total_ops, per_row)."""
    solved = 0
    total_ops = 0
    rows = []
    for tid, sd in zip(task_ids, seeds):
        task = D.build_task_instance(tid, sd, "selfmod_dev")
        p, ops, st = run_strategy(S, task, budget)
        total_ops += ops
        if st == "solved":
            solved += 1
        rows.append({"task": tid, "seed": sd, "solved": st == "solved",
                     "status": st, "ops": ops})
    return solved, total_ops, rows


# ---------------------------------------------------------------------------
# improve(): diagnose -> propose -> test -> accept
# ---------------------------------------------------------------------------

def improve(S_parent: Strategy, task_ids: list[str],
            diag_seeds: list[int], test_seeds: list[int], budget: int,
            rng: random.Random | None = None, margin: int = 1,
            choice: str = "best"):
    """One self-modification round.

    choice == "best": test all edits, accept the best-improving one (SELF_MOD).
    choice == "random": test one randomly chosen edit, accept it if it improves
        the parent on the fresh split by `margin` (RANDOM_EDIT).
    Returns dict with S_child, edit, accepted, parent_test_solved, child_test_solved,
    selfmod_ops, tested, diagnosis rows.
    """
    # diagnose (parent on diagnosis split; recorded for lineage)
    diag_solved, diag_ops, diag_rows = score_strategy(S_parent, task_ids, diag_seeds, budget)

    # parent re-scored on the FRESH split -> the acceptance baseline
    parent_solved, parent_ops, _ = score_strategy(S_parent, task_ids, test_seeds, budget)
    selfmod_ops = diag_ops + parent_ops

    edits = propose_edits(S_parent)
    if choice == "random":
        if rng is None:
            rng = random.Random(0)
        edits = [rng.choice(edits)]

    best = None  # (solved, ops, edit, S_child)
    tested = 0
    for e in edits:
        Sc = apply_edit(S_parent, e)
        cs, co, _ = score_strategy(Sc, task_ids, test_seeds, budget)
        selfmod_ops += co
        tested += 1
        if best is None or cs > best[0] or (cs == best[0] and co < best[1]):
            best = (cs, co, e, Sc)

    accepted = False
    S_child = S_parent
    child_solved = parent_solved
    edit = None
    if best is not None and best[0] >= parent_solved + margin:
        S_child = best[3]
        child_solved = best[0]
        edit = best[2]
        accepted = True

    return {
        "S_child": S_child,
        "edit": edit,
        "accepted": accepted,
        "parent_test_solved": parent_solved,
        "child_test_solved": child_solved,
        "diag_solved": diag_solved,
        "selfmod_ops": selfmod_ops,
        "tested": tested,
        "n_edits": len(propose_edits(S_parent)),
        "diagnosis": diag_rows,
    }


def lineage(G0, task_ids, diag_seeds, test_seeds, budget, gens=3, rng=None,
            choice="best"):
    """Run G0 -> G1 -> G2 -> ... and return the chain plus per-round records."""
    chain = [G0]
    records = []
    S = G0
    for g in range(gens):
        rec = improve(S, task_ids, diag_seeds, test_seeds, budget, rng=rng, choice=choice)
        records.append(rec)
        S = rec["S_child"]
        chain.append(S)
    return chain, records


def default_dev_tasks():
    """The non-graph SO-2 discovery curriculum (INF-1's learning set)."""
    from cain.meta_v3 import runner as R
    return [t for t in R.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"]

"""SELFMOD-1 strategy language: the improvement machinery as an executable strategy program.

A strategy S is an ordered list of phases:
    phase := (generator, depth, budget_share, order_key, prune_rule, head_set)

Running S on a task executes the phases in order until the task is solved or the
budget is spent. A phase enumerates candidate programs from its generator over the
FROZEN V0 micro-IR, orders them by order_key, prunes by prune_rule, and tests each
surviving candidate against the fail-closed gate (cain.meta_v3.ops.evaluate).

Two fields are genuinely editable and behaviour-changing:
  - budget_share: a phase stops once it has consumed budget_share * budget ops of
    its own (share < 1.0 moves on to later phases earlier). share == 1.0 means the
    global budget is the only cap (this reproduces INF-1 G0 exactly).
  - head_inits / head_emits: the scalar-head set a phase tries when wrapping a
    vector program for int output.

Human input (recorded): this language, the G0 encoding, the feature definitions.
Adapted technique: bottom-up enumerative synthesis with observational-equivalence
pruning (Udupa et al. 2013); strategy-as-program edit space. Not original.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

from cain.ksr81r import micro_ir as IR
from cain.meta_v3 import ops as O

HEAD_INITS = ("const_0", "first_x")
HEAD_EMITS = ("last", "max_vec", "min_vec", "sum_vec")

GENERATORS = ("single_stage", "diff_pairs", "pipe_chain", "sum_pairs", "map_then_scan")
ORDER_KEYS = ("index", "learned", "size", "kind")
PRUNE_RULES = ("dedup", "none")


# ---------------------------------------------------------------------------
# Features (identical to inf1/inventor.py so G0 ordering matches)
# ---------------------------------------------------------------------------

def vfeat(p: dict) -> str:
    k = p["kind"]
    if k == "SEQ_SCAN":
        return f"scan:{p.get('step_tag')}:{p['init']}"
    if k == "WINDOW_REDUCE":
        return f"win:{p['agg']}:{p['win_mode']}"
    if k == "TWO_STAGE_COMP" and p.get("combiner") == "emit_diff_two_prims":
        return f"diff:{vfeat(p['stage1'])}|{vfeat(p['stage1b'])}"
    return k


def vparts(p: dict) -> list[str]:
    if p["kind"] == "TWO_STAGE_COMP" and p.get("combiner") == "emit_diff_two_prims":
        return [vfeat(p["stage1"]), vfeat(p["stage1b"]), "depth3"]
    return [vfeat(p), "depth2"]


def hfeat(otag: str, init: str, em: str) -> str:
    return f"head:{otag}:{init}:{em}"


def features_of(prog: dict) -> list[str]:
    if prog["kind"] == "TWO_STAGE_COMP" and "stage2" in prog:
        s2 = prog["stage2"]
        return vparts(prog["stage1"]) + [vfeat(prog["stage1"]),
                                         hfeat(s2.get("step_tag"), s2["init"], s2["emit"])]
    return vparts(prog) + [vfeat(prog)]


def _score(prior, keys):
    return sum(prior.get(k, 0.0) for k in keys)


def _run(p, x):
    try:
        v = IR.run_micro_program(p, x)
        return tuple(v) if isinstance(v, list) else v
    except Exception:
        return "ERR"


# ---------------------------------------------------------------------------
# Phase + Strategy
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Phase:
    generator: str          # one of GENERATORS
    depth: int              # 1, 2, 3 (label)
    budget_share: float     # (0, 1]
    order_key: str          # one of ORDER_KEYS
    prune_rule: str         # one of PRUNE_RULES
    head_inits: tuple = HEAD_INITS
    head_emits: tuple = HEAD_EMITS
    pipe_combiners: tuple = ("pipe_direct", "pipe_x_minus_z", "pipe_z_minus_x")
    stage2_inits: tuple = ("const_0", "first_x")


Strategy = list[Phase]


def _make_head(i: str, e: str, ftag: str, otag: str, ast: dict) -> dict:
    return {"kind": "SEQ_SCAN", "init": i, "step_ast": ast, "emit": e,
            "family_tag": ftag, "step_tag": otag}


def _sort_key(key: str, prior, keyf):
    if key == "index":
        return None
    if key == "learned":
        return lambda c: -_score(prior, keyf(c)) if prior else 0.0
    if key == "size":
        def sz(c):
            if isinstance(c, tuple):  # diff_pairs candidate is a pair
                return IR.program_ast_size(c[0]) + IR.program_ast_size(c[1])
            return IR.program_ast_size(c)
        return sz
    if key == "kind":
        def kd(c):
            if isinstance(c, tuple):
                return (c[0]["kind"], c[1]["kind"])
            return (c["kind"],)
        return kd
    raise ValueError(key)


def _order(items, keyf, rng):
    if rng is not None:
        items = list(items)
        rng.shuffle(items)
        return items
    if keyf is None:
        return list(items)
    return sorted(items, key=keyf)  # stable: ties keep enumeration index


# ---------------------------------------------------------------------------
# Strategy runner
# ---------------------------------------------------------------------------

def run_strategy(strategy: Strategy, task: dict, budget: int,
                 prior: dict | None = None, rng: random.Random | None = None):
    """Returns (program or None, ops, status). Deterministic given prior/rng."""
    xs = [x for x, _ in task["train"]]
    ys = [y for _, y in task["train"]]
    want_list = task["out_type"] == "list"
    st = {"ops": 0}

    def sig(p):
        st["ops"] += len(xs)
        return tuple(_run(p, x) for x in xs)

    def try_prog(p):
        for x, y in zip(xs, ys):
            st["ops"] += 1
            v = _run(p, x)
            if (list(v) if isinstance(v, tuple) else v) != y:
                return False
        r = O.evaluate(p, task)
        st["ops"] += r["ops"]
        return r["solved"]

    def head_phase(vecs, heads, limit):
        for v in vecs:
            if want_list:
                if try_prog(v):
                    return v
            else:
                for (f, o, a, i, e) in heads:
                    p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "pipe_direct",
                         "stage2": _make_head(i, e, f, o, a)}
                    if try_prog(p):
                        return p
                    if st["ops"] > limit:
                        return None
            if st["ops"] > limit:
                return None
        return None

    state = {"seen": set(), "level1": None}
    for ph in strategy:
        # effective per-phase limit: share == 1.0 -> global budget is the only cap
        ph_limit = min(budget, st["ops"] + ph.budget_share * budget)
        heads = [(f, o, a, i, e)
                 for (f, o, a) in IR.SEQ_STEP_TEMPLATES
                 for i in ph.head_inits for e in ph.head_emits]
        if prior is not None and ph.order_key == "learned":
            heads = sorted(heads, key=lambda h: -_score(prior, [hfeat(h[1], h[3], h[4])]))
        p = _run_phase(ph, task, budget, ph_limit, prior, st, sig, try_prog,
                       head_phase, heads, state, rng)
        if p:
            return p, st["ops"], "solved"
        if st["ops"] > budget:
            return None, st["ops"], "budget"
    return None, st["ops"], "exhausted"


def _level1(task, st, sig, state):
    if state["level1"] is None:
        level1, seen = [], state["seen"]
        for p in IR.enumerate_single_stage_space(task["domain"], "list"):
            s = sig(p)
            if "ERR" in s or s in seen:
                continue
            seen.add(s)
            level1.append(p)
        state["level1"] = level1
    return state["level1"]


def _run_phase(ph, task, budget, limit, prior, st, sig, try_prog, head_phase, heads, state, rng):
    domain = task["domain"]

    if ph.generator == "single_stage":
        level1 = _level1(task, st, sig, state)
        if st["ops"] > limit:
            return None
        keyf = _sort_key(ph.order_key, prior, vparts)
        vecs = _order(level1, keyf, rng)
        return head_phase(vecs, heads, limit)

    if ph.generator == "diff_pairs":
        level1 = _level1(task, st, sig, state)
        if st["ops"] > limit:
            return None
        pairs = [(a, b) for a in level1 for b in level1 if a is not b]
        pair_keyf = lambda ab: [vfeat(ab[0]), vfeat(ab[1]), "depth3",
                                f"diff:{vfeat(ab[0])}|{vfeat(ab[1])}"]
        keyf = _sort_key(ph.order_key, prior, pair_keyf)
        for a, b in _order(pairs, keyf, rng):
            q = {"kind": "TWO_STAGE_COMP", "stage1": a, "stage1b": b,
                 "combiner": "emit_diff_two_prims"}
            s = sig(q)
            if st["ops"] > limit:
                return None
            if "ERR" in s or s in state["seen"]:
                continue
            state["seen"].add(s)
            r = head_phase([q], heads, limit)
            if r:
                return r
            if st["ops"] > limit:
                return None
        return None

    if ph.generator == "pipe_chain":
        level1 = _level1(task, st, sig, state)
        vecs = [v for v in level1 if v["kind"] == "SEQ_SCAN" and v.get("emit") == "vec"]
        keyf = _sort_key(ph.order_key, prior, vparts)
        s2_emits = ("vec",) if task["out_type"] == "list" else ("last", "max_vec", "sum_vec")
        for v in _order(vecs, keyf, rng):
            for comb in ph.pipe_combiners:
                for (ftag, otag, ast) in IR.SEQ_STEP_TEMPLATES:
                    for em in s2_emits:
                        for i in ph.stage2_inits:
                            p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": comb,
                                 "stage2": _make_head(i, em, ftag, otag, ast)}
                            if try_prog(p):
                                return p
                            if st["ops"] > limit:
                                return None
        return None

    if ph.generator == "sum_pairs":
        level1 = _level1(task, st, sig, state)
        keyf = _sort_key(ph.order_key, prior, vparts)
        for v in _order(level1, keyf, rng):
            p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "pipe_direct",
                 "stage2": {"kind": "SEQ_SCAN", "init": "const_0", "emit": "vec",
                            "step_ast": {"op": "add", "args": ["acc", "x"]},
                            "family_tag": "accum", "step_tag": "add"}}
            if try_prog(p):
                return p
            if st["ops"] > limit:
                return None
        return None

    if ph.generator == "map_then_scan":
        level1 = _level1(task, st, sig, state)
        keyf = _sort_key(ph.order_key, prior, vparts)
        for v in _order(level1, keyf, rng):
            p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "pipe_direct",
                 "stage2": {"kind": "SEQ_SCAN", "init": "const_0", "emit": "last",
                            "step_ast": {"op": "add", "args": ["acc", "x"]},
                            "family_tag": "accum", "step_tag": "add"}}
            if try_prog(p):
                return p
            if st["ops"] > limit:
                return None
        return None

    raise ValueError(ph.generator)


# ---------------------------------------------------------------------------
# G0 = the INF-1 inventor written in the strategy language (no learned prior)
# ---------------------------------------------------------------------------

G0_STRATEGY: Strategy = [
    Phase("single_stage", depth=2, budget_share=1.0, order_key="index", prune_rule="dedup"),
    Phase("diff_pairs", depth=3, budget_share=1.0, order_key="index", prune_rule="dedup"),
]


if __name__ == "__main__":
    print("strategy_lang loaded; G0 has", len(G0_STRATEGY), "phases")

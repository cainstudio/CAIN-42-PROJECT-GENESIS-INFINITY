"""GENESIS-INF-1 inventor: bottom-up search over the FROZEN V0 micro-IR, with
(1) observational-equivalence pruning on train inputs, (2) iterative deepening
(depth 2 = single-stage vector + scalar head; depth 3 = difference of two vectors + head),
(3) an optional search PRIOR = feature counts learned from the inventor's own past
inventions. The prior only changes ORDER; the space and the acceptance gate are fixed.
Cost unit: one program execution on one input (as cain.meta_v3.ops.evaluate).
Adapted technique: bottom-up enumerative synthesis with observational equivalence
(Udupa et al. 2013; Albarghouthi et al. 2013); learned ordering as in DreamCoder-style
library priors (Ellis et al. 2021), much simplified. Not original."""
from __future__ import annotations
import random
from cain.ksr81r import micro_ir as IR
from cain.meta_v3 import ops as O

HEAD_INITS = ("const_0", "first_x")
HEAD_EMITS = ("last", "max_vec", "min_vec", "sum_vec")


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
    """Features recorded when an invention succeeds."""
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


def invent(task: dict, budget: int, prior: dict | None = None, order_rng: random.Random | None = None):
    """Returns (program or None, ops, status). Deterministic for a given prior / rng."""
    xs = [x for x, _ in task["train"]]
    ys = [y for _, y in task["train"]]
    want_list = task["out_type"] == "list"
    st = {"ops": 0}

    def order(items, keyf):
        idx = list(range(len(items)))
        if order_rng is not None:
            order_rng.shuffle(idx)
        elif prior:
            idx.sort(key=lambda i: (-_score(prior, keyf(items[i])), i))   # ties: enumeration index
        return [items[i] for i in idx]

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

    heads = [(f, o, a, i, e) for (f, o, a) in IR.SEQ_STEP_TEMPLATES for i in HEAD_INITS for e in HEAD_EMITS]
    heads = order(heads, lambda h: [hfeat(h[1], h[3], h[4])])

    def head_phase(vecs):
        for v in vecs:
            if want_list:
                if try_prog(v):
                    return v
            else:
                for (f, o, a, i, e) in heads:
                    p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "pipe_direct",
                         "stage2": {"kind": "SEQ_SCAN", "init": i, "step_ast": a, "emit": e,
                                    "family_tag": f, "step_tag": o}}
                    if try_prog(p):
                        return p
                    if st["ops"] > budget:
                        return None
            if st["ops"] > budget:
                return None
        return None

    level1, seen = [], set()
    for p in IR.enumerate_single_stage_space(task["domain"], "list"):
        s = sig(p)
        if "ERR" in s or s in seen:
            continue
        seen.add(s)
        level1.append(p)
    if st["ops"] > budget:
        return None, st["ops"], "budget"
    level1 = order(level1, vparts)
    p = head_phase(level1)
    if p:
        return p, st["ops"], "solved"
    if st["ops"] > budget:
        return None, st["ops"], "budget"
    pairs = [(a, b) for a in level1 for b in level1 if a is not b]
    pairs = order(pairs, lambda ab: [vfeat(ab[0]), vfeat(ab[1]), "depth3",
                                     f"diff:{vfeat(ab[0])}|{vfeat(ab[1])}"])
    vecs = []
    for a, b in pairs:
        q = {"kind": "TWO_STAGE_COMP", "stage1": a, "stage1b": b, "combiner": "emit_diff_two_prims"}
        s = sig(q)
        if st["ops"] > budget:
            return None, st["ops"], "budget"
        if "ERR" in s or s in seen:
            continue
        seen.add(s)
        r = head_phase([q])
        if r:
            return r, st["ops"], "solved"
        if st["ops"] > budget:
            return None, st["ops"], "budget"
    return None, st["ops"], "exhausted"


def learn(prior: dict | None, solved_programs: list[dict]) -> dict:
    """Successor prior: add log-free counts of features of the inventor's own verified inventions."""
    new = dict(prior or {})
    for p in solved_programs:
        for f in features_of(p):
            new[f] = new.get(f, 0.0) + 1.0
    return new


def shuffled(prior: dict, seed: int) -> dict:
    keys = sorted(prior)
    vals = [prior[k] for k in keys]
    random.Random(seed).shuffle(vals)
    return dict(zip(keys, vals))

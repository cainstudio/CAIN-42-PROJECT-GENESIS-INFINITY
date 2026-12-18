"""ITI-1 (Improve The Improver) — the editable improvement machinery.

A STRATEGY is a JSON-serialisable dict that fully determines how the inventor searches for a
program and how it learns from its own past results. It is interpreted by `invent()` below; the
improver can rewrite every field (see meta.py). All candidate programs are built from the FROZEN
V0 micro-IR (cain.ksr81r.micro_ir) and every solve goes through the frozen fail-closed gate
cain.meta_v3.ops.evaluate. Cost unit: one program execution on one input (as INF-1).

Strategy fields (the language is human-written, recorded as human input; every strategy in it
is written by the improver):
  phases       : ordered list of generator names, run until solved or budget spent
                 head     single-stage vector -> scalar head (pipe_direct)          [INF-1 phase 1]
                 diff     difference of two vectors -> head (emit_diff_two_prims)    [INF-1 phase 2]
                 pipe_xz  combiner pipe_x_minus_z     then head
                 pipe_zx  combiner pipe_z_minus_x     then head
                 pipe_abs combiner pipe_abs_x_minus_z then head
                 pipe_half combiner pipe_above_half_z then head
                 maxzx    emit_max_z_minus_x (direct int output, no head)
                 direct   single-stage scalar programs (int emits, no head)
  shares       : per-phase cap on the fraction of the budget spent so far when the phase may still run
                 (1.0 = no cap). Phases past their cap are skipped.
  inits, emits : head init and emit sets (subsets of the frozen SEQ_INIT_MODES / scalar emits)
  prune        : {"drop_const": bool, "drop_identity": bool}  (dedup by train signature is always on)
  order        : "prior" (learned scores, ties by enumeration index) or "enum"
  learn        : the learning rule: {"rule": "count"|"cost"|"none", "fail_penalty": float,
                 "decay": float, "phase_credit": bool}
"""
from __future__ import annotations
import hashlib, json, math, random
from cain.ksr81r import micro_ir as IR
from cain.meta_v3 import ops as O

GENERATORS = ("head", "diff", "pipe_xz", "pipe_zx", "pipe_abs", "pipe_half", "maxzx", "direct")
PIPES = {"pipe_xz": "pipe_x_minus_z", "pipe_zx": "pipe_z_minus_x",
         "pipe_abs": "pipe_abs_x_minus_z", "pipe_half": "pipe_above_half_z"}
ALL_INITS = tuple(IR.SEQ_INIT_MODES)                 # const_0, const_1, first_x, neg_inf
ALL_EMITS = ("last", "max_vec", "min_vec", "sum_vec")

G0 = {  # INF-1's inventor written in this language (equivalence-checked in equivalence.py)
    "phases": ["head", "diff"],
    "shares": [1.0, 1.0],
    "inits": ["const_0", "first_x"],
    "emits": ["last", "max_vec", "min_vec", "sum_vec"],
    "prune": {"drop_const": False, "drop_identity": False},
    "order": "prior",
    "learn": {"rule": "count", "fail_penalty": 0.0, "decay": 1.0, "phase_credit": False},
}


def canon(s: dict) -> str:
    return json.dumps(s, sort_keys=True, separators=(",", ":"))


def shash(s: dict) -> str:
    return hashlib.sha256(canon(s).encode()).hexdigest()


def validate(s: dict) -> None:
    assert s["phases"] and all(p in GENERATORS for p in s["phases"]), s["phases"]
    assert len(s["shares"]) == len(s["phases"]) and all(0.0 < x <= 1.0 for x in s["shares"])
    assert s["inits"] and set(s["inits"]) <= set(ALL_INITS)
    assert s["emits"] and set(s["emits"]) <= set(ALL_EMITS)
    assert s["order"] in ("prior", "enum")
    assert s["learn"]["rule"] in ("count", "cost", "none")


# ---------------------------------------------------------------- features (as INF-1, plus phase)
def vfeat(p):
    k = p["kind"]
    if k == "SEQ_SCAN":
        return f"scan:{p.get('step_tag')}:{p['init']}"
    if k == "WINDOW_REDUCE":
        return f"win:{p['agg']}:{p['win_mode']}"
    if k == "TWO_STAGE_COMP" and p.get("combiner") == "emit_diff_two_prims":
        return f"diff:{vfeat(p['stage1'])}|{vfeat(p['stage1b'])}"
    return k


def vparts(p):
    if p["kind"] == "TWO_STAGE_COMP" and p.get("combiner") == "emit_diff_two_prims":
        return [vfeat(p["stage1"]), vfeat(p["stage1b"]), "depth3"]
    return [vfeat(p), "depth2"]


def hfeat(otag, init, em):
    return f"head:{otag}:{init}:{em}"


def features_of(prog: dict, phase: str | None, phase_credit: bool) -> list[str]:
    if prog["kind"] == "TWO_STAGE_COMP" and "stage2" in prog:
        s2 = prog["stage2"]
        f = vparts(prog["stage1"]) + [vfeat(prog["stage1"]), hfeat(s2.get("step_tag"), s2["init"], s2["emit"])]
    elif prog["kind"] == "TWO_STAGE_COMP":
        f = vparts(prog["stage1"]) + [vfeat(prog["stage1"])]
    else:
        f = vparts(prog) + [vfeat(prog)]
    if phase_credit and phase:
        f.append(f"phase:{phase}")
    return f


def _score(prior, keys):
    return sum(prior.get(k, 0.0) for k in keys)


def _run(p, x):
    try:
        v = IR.run_micro_program(p, x)
        return tuple(v) if isinstance(v, list) else v
    except Exception:
        return "ERR"


# ---------------------------------------------------------------- the interpreter
def invent(S: dict, task: dict, budget: int, prior: dict | None = None):
    """Run strategy S on one task. Returns (program|None, ops, status, phase_that_solved)."""
    xs = [x for x, _ in task["train"]]
    ys = [y for _, y in task["train"]]
    want_list = task["out_type"] == "list"
    st = {"ops": 0}
    use_prior = S["order"] == "prior" and prior
    # phase ordering may itself be learned: phase:<name> scores reorder phases (stable)
    phases = list(zip(S["phases"], S["shares"]))
    if use_prior and S["learn"].get("phase_credit"):
        idx = sorted(range(len(phases)), key=lambda i: (-prior.get(f"phase:{phases[i][0]}", 0.0), i))
        phases = [phases[i] for i in idx]

    def order(items, keyf):
        if not use_prior:
            return items
        idx = sorted(range(len(items)), key=lambda i: (-_score(prior, keyf(items[i])), i))
        return [items[i] for i in idx]

    def over():
        return st["ops"] > budget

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

    heads = [(f, o, a, i, e) for (f, o, a) in IR.SEQ_STEP_TEMPLATES for i in S["inits"] for e in S["emits"]]
    heads = order(heads, lambda h: [hfeat(h[1], h[3], h[4])])

    def with_heads(stage1, comb, extra=None):
        """Try every head on a stage-1 candidate. Returns prog, None (not found) or 'BUDGET'."""
        for (f, o, a, i, e) in heads:
            p = {"kind": "TWO_STAGE_COMP", "stage1": stage1, "combiner": comb,
                 "stage2": {"kind": "SEQ_SCAN", "init": i, "step_ast": a, "emit": e, "family_tag": f, "step_tag": o}}
            if extra:
                p.update(extra)
            if try_prog(p):
                return p
            if over():
                return "BUDGET"
        return None

    # level-1 vectors, shared by every phase (built lazily, charged once)
    L1 = {}

    def level1():
        if "v" in L1:
            return L1["v"]
        vec, seen = [], set()
        for p in IR.enumerate_single_stage_space(task["domain"], "list"):
            s = sig(p)
            if "ERR" in s or s in seen:
                continue
            if S["prune"]["drop_const"] and all(len(set(v)) <= 1 for v in s if isinstance(v, tuple)):
                continue
            if S["prune"]["drop_identity"] and all(list(v) == list(IR._extract_seq_and_param(x)[0]) for v, x in zip(s, xs)):
                continue
            seen.add(s)
            vec.append(p)
        L1["v"] = order(vec, vparts)
        L1["seen"] = seen
        return L1["v"]

    for ph, share in phases:
        if over():
            return None, st["ops"], "budget", None
        if share < 1.0 and st["ops"] > share * budget:
            continue
        if ph == "direct":
            if want_list:
                continue
            cands = order(IR.enumerate_single_stage_space(task["domain"], "int"), vparts)
            for p in cands:
                if try_prog(p):
                    return p, st["ops"], "solved", ph
                if over():
                    return None, st["ops"], "budget", None
            continue
        vecs = level1()
        if over():
            return None, st["ops"], "budget", None
        if ph == "head":
            for v in vecs:
                if want_list:
                    if try_prog(v):
                        return v, st["ops"], "solved", ph
                else:
                    r = with_heads(v, "pipe_direct")
                    if r == "BUDGET":
                        return None, st["ops"], "budget", None
                    if r:
                        return r, st["ops"], "solved", ph
                if over():
                    return None, st["ops"], "budget", None
        elif ph in PIPES:
            if want_list:
                continue
            for v in vecs:
                r = with_heads(v, PIPES[ph])
                if r == "BUDGET":
                    return None, st["ops"], "budget", None
                if r:
                    return r, st["ops"], "solved", ph
        elif ph == "maxzx":
            if want_list:
                continue
            for v in vecs:
                p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "emit_max_z_minus_x"}
                if try_prog(p):
                    return p, st["ops"], "solved", ph
                if over():
                    return None, st["ops"], "budget", None
        elif ph == "diff":
            pairs = [(a, b) for a in vecs for b in vecs if a is not b]
            pairs = order(pairs, lambda ab: [vfeat(ab[0]), vfeat(ab[1]), "depth3", f"diff:{vfeat(ab[0])}|{vfeat(ab[1])}"])
            for a, b in pairs:
                q = {"kind": "TWO_STAGE_COMP", "stage1": a, "stage1b": b, "combiner": "emit_diff_two_prims"}
                s = sig(q)
                if over():
                    return None, st["ops"], "budget", None
                if "ERR" in s or s in L1["seen"]:
                    continue
                L1["seen"].add(s)
                if want_list:
                    if try_prog(q):
                        return q, st["ops"], "solved", ph
                    if over():
                        return None, st["ops"], "budget", None
                    continue
                r = with_heads(q, "pipe_direct")
                if r == "BUDGET":
                    return None, st["ops"], "budget", None
                if r:
                    return r, st["ops"], "solved", ph
    return None, st["ops"], ("budget" if over() else "exhausted"), None


# ---------------------------------------------------------------- the learning rule (editable)
def learn(S: dict, prior: dict | None, results: list[dict]) -> dict:
    """results: [{"prog": dict|None, "ops": int, "phase": str|None, "budget": int}]"""
    L = S["learn"]
    new = {k: v * L.get("decay", 1.0) for k, v in (prior or {}).items()}
    if L["rule"] == "none":
        return new
    for r in results:
        if r["prog"] is not None:
            w = 1.0
            if L["rule"] == "cost":   # cheap finds count more: 1 + log2(budget/ops)
                w = 1.0 + math.log2(max(1.0, r["budget"] / max(1, r["ops"])))
            for f in features_of(r["prog"], r.get("phase"), L.get("phase_credit", False)):
                new[f] = new.get(f, 0.0) + w
    fp = L.get("fail_penalty", 0.0)
    if fp:
        n_fail = sum(1 for r in results if r["prog"] is None)
        if n_fail:
            new["depth3"] = new.get("depth3", 0.0) + fp * n_fail   # failures push toward deeper search
    return new

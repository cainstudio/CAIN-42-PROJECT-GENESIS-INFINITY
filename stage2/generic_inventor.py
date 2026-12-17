"""GENERIC inventor (Stage 2 dev): bottom-up enumeration over the FROZEN V0 micro-IR with
observational-equivalence pruning on the task's train inputs. No family names, no task names.
Cost unit = one program execution on one input (same unit as ops.evaluate).
Adaptation of standard bottom-up synthesis (e.g. Udupa et al. 2013 / Albarghouthi et al. 2013)."""
import sys, json
from cain.ksr81r import micro_ir as IR
from cain.meta_v3 import ops as O

def _run(p, x):
    try:
        v = IR.run_micro_program(p, x)
        return tuple(v) if isinstance(v, list) else v
    except Exception:
        return "ERR"

def invent(task, budget=10**6, depth=3):
    xs = [x for x, _ in task["train"]]; ys = [y for _, y in task["train"]]
    want_list = task["out_type"] == "list"
    ops = 0
    def sig(p):
        nonlocal ops
        ops += len(xs)
        return tuple(_run(p, x) for x in xs)
    level1, seen = [], set()
    for p in IR.enumerate_single_stage_space(task["domain"], "list"):
        s = sig(p)
        if "ERR" in s or s in seen: continue
        seen.add(s); level1.append(p)
        if ops > budget: return None, ops, "budget"
    r = _heads(level1, task, xs, ys, want_list, budget, ops)
    ops = r[1]
    if r[0] or r[2] == "budget" or depth < 3: return r
    vecs = []
    if depth >= 3:   # one generic nesting step: pairwise difference of distinct level-1 vectors
        for i, a in enumerate(level1):
            for b in level1[i+1:]:
                for p in ({"kind": "TWO_STAGE_COMP", "stage1": a, "stage1b": b, "combiner": "emit_diff_two_prims"},
                          {"kind": "TWO_STAGE_COMP", "stage1": b, "stage1b": a, "combiner": "emit_diff_two_prims"}):
                    s = sig(p)
                    if "ERR" in s or s in seen: continue
                    seen.add(s); vecs.append(p)
                if ops > budget: return None, ops, "budget"
    return _heads(vecs, task, xs, ys, want_list, budget, ops)

def _heads(vecs, task, xs, ys, want_list, budget, ops0):
    ops = ops0
    def try_prog(p):
        nonlocal ops
        for x, y in zip(xs, ys):
            ops += 1
            v = _run(p, x)
            if (list(v) if isinstance(v, tuple) else v) != y: return False
        r = O.evaluate(p, task); ops += r["ops"]
        return r["solved"]
    for v in vecs:
        if want_list:
            if try_prog(v): return v, ops, "solved"
            continue
        for comb in ("pipe_direct",):
            for ftag, otag, ast in IR.SEQ_STEP_TEMPLATES:
                for init in ("const_0", "first_x"):
                    for em in ("last", "max_vec", "min_vec", "sum_vec"):
                        p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": comb,
                             "stage2": {"kind": "SEQ_SCAN", "init": init, "step_ast": ast, "emit": em}}
                        if try_prog(p): return p, ops, "solved"
                        if ops > budget: return None, ops, "budget"
    return None, ops, "exhausted"

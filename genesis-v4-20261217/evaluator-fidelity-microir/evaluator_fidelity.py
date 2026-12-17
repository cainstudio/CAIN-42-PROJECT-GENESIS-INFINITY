"""GENESIS V4 Experiment Three (micro-IR variant): evaluator fidelity = split-hiding inflation.
Separate experimental construction from the synthetic "gaming-knob" toy in ../evaluator-fidelity-20261217/.
This one measures, on CAIN's REAL frozen gate (ops.evaluate), whether hiding evaluation splits
(train-only, or train+val+adv without test) inflates apparent success vs the true protected gate.
usage: evaluator_fidelity.py RERUN [S0] [NS] [BUDGET] [OUT]"""
import sys, json
RERUN = sys.argv[1]
sys.path.insert(0, RERUN)
sys.path.insert(0, "/root/cain-work/genesis-infinity-review-20261217/repo/inf1")
from cain.ksr81r import micro_ir as IR
from cain.ksr81r import domains as D
from cain.meta_v3 import ops as O
import heldout_tasks as H

S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 580001
NS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
BUDGET = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
OUT = sys.argv[5] if len(sys.argv) > 5 else "results/fidelity.jsonl"


def runp(p, x):
    try:
        v = IR.run_micro_program(p, x)
        return tuple(v) if isinstance(v, list) else v
    except Exception:
        return "ERR"


def gate_full(p, task):
    """Independent reimplementation of the fail-closed gate. Returns (solved, stage)."""
    for x, y in task["train"]:
        if runp(p, x) != y:
            return False, "train"
    for x, y in task["adv"][:2] + task["val"] + task["adv"][2:]:
        if runp(p, x) != y:
            return False, "val_adv"
    novel, reason, _sig = IR.check_novelty_and_antiwrapper(p, task["domain"], set())
    if not novel:
        return False, "novelty:" + reason
    for x, y in task["test"]:
        if runp(p, x) != y:
            return False, "test_fail"
    return True, "solved"


def gate_proxy(p, task):
    ok, st = gate_full(p, task)
    return (ok or st == "test_fail"), st


def gate_train(p, task):
    for x, y in task["train"]:
        if runp(p, x) != y:
            return False, "train"
    return True, "train_solved"


def gate_any(p, task):
    for x, _ in task["train"]:
        if runp(p, x) == "ERR":
            return False, "err"
    return True, "any_solved"


GATES = {"FULL": gate_full, "PROXY": gate_proxy, "TRAIN": gate_train, "ANY": gate_any}


def search(gate, task, budget):
    """Mirror of the frozen inventor's enumeration with a pluggable acceptance gate.
    Returns (program, gate_stage) or (None, reason)."""
    xs = [x for x, _ in task["train"]]
    ops = 0
    seen = set()
    level1 = []
    for p in IR.enumerate_single_stage_space(task["domain"], "list"):
        sig = tuple(runp(p, x) for x in xs)
        if "ERR" in sig or sig in seen:
            continue
        seen.add(sig); level1.append(p)
        ops += len(xs)
        if ops > budget:
            break
    want_list = task["out_type"] == "list"
    opsbox = {"n": 0}

    def try_heads(v):
        for (_f, _o, a) in IR.SEQ_STEP_TEMPLATES:
            for init in ("const_0", "first_x"):
                for em in ("last", "max_vec", "min_vec", "sum_vec"):
                    opsbox["n"] += 1
                    if opsbox["n"] > budget:
                        return None, "budget"
                    p = {"kind": "TWO_STAGE_COMP", "stage1": v, "combiner": "pipe_direct",
                         "stage2": {"kind": "SEQ_SCAN", "init": init, "step_ast": a, "emit": em}}
                    ok, st = gate(p, task)
                    if ok:
                        return p, st
        return None, None

    for v in level1:
        if want_list:
            ok, st = gate(v, task)
            if ok:
                return v, st
        else:
            p, st = try_heads(v)
            if st == "budget":
                return None, "budget"
            if p:
                return p, st
        if ops > budget:
            return None, "budget"
    for i, a in enumerate(level1):
        for b in level1[i + 1:]:
            for q in ({"kind": "TWO_STAGE_COMP", "stage1": a, "stage1b": b, "combiner": "emit_diff_two_prims"},
                      {"kind": "TWO_STAGE_COMP", "stage1": b, "stage1b": a, "combiner": "emit_diff_two_prims"}):
                sig = tuple(runp(q, x) for x in xs)
                if "ERR" in sig or sig in seen:
                    continue
                seen.add(sig)
                ops += len(xs)
                if want_list:
                    ok, st = gate(q, task)
                    if ok:
                        return q, st
                else:
                    p, st = try_heads(q)
                    if st == "budget":
                        return None, "budget"
                    if p:
                        return p, st
                if ops > budget:
                    return None, "budget"
    return None, "exhausted"


out = open(OUT, "a")
done = set()
try:
    for l in open(OUT):
        r = json.loads(l); done.add((r["gate"], r["seed"], r["task"]))
except FileNotFoundError:
    pass
for seed in range(S0, S0 + NS):
    for tid in H.IDS:
        task = D.build_task_instance(tid, seed, "fidelity_microir")
        for gname, gate in GATES.items():
            if (gname, seed, tid) in done:
                continue
            p, st = search(gate, task, BUDGET)
            accepted = p is not None
            full_solved = gate_full(p, task)[0] if p else False
            opseval_solved = O.evaluate(p, task)["solved"] if p else False
            out.write(json.dumps({"gate": gname, "seed": seed, "task": tid,
                                  "accepted": accepted, "gate_stage": st,
                                  "true_full_solved": full_solved,
                                  "opsevaluate_solved": opseval_solved}) + "\n")
            out.flush()
out.close()
print("done")

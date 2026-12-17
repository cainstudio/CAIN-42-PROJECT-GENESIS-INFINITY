"""Is V5 WINDOW_SPAN already expressible in the frozen V0 micro-IR? (no V5/ext3 kinds used)"""
import sys, json
sys.path.insert(0, sys.argv[1])
from cain.meta_v3 import newbench as NB, ops as O
from cain.ksr81r import domains as D
fn = {s["id"]: s["fn"] for s in NB.SPECS + NB.DEV_SPECS}
print("same function dev/held-out:",
      {a: fn[a] is fn[b] for a, b in [("nb_dev_window_span","nb_window_span"),("nb_dev_window_kth","nb_window_kth"),("nb_dev_regime","nb_seg_regime")]})
def wr(w, agg): return {"kind": "WINDOW_REDUCE", "win_mode": w, "agg": agg, "emit": "vec"}
def span_vec(w): return {"kind": "TWO_STAGE_COMP", "stage1": wr(w,"max"), "stage1b": wr(w,"min"), "combiner": "emit_diff_two_prims"}
def reduce(p, em):  # pipe a vector into an identity scan, emit an aggregate
    return {"kind": "TWO_STAGE_COMP", "stage1": p, "combiner": "pipe_direct",
            "stage2": {"kind": "SEQ_SCAN", "init": "const_0", "step_ast": "x", "emit": em}}
cands = [reduce(span_vec(w), em) for w in ("param_k","const_2","const_3","const_4") for em in ("max_vec","min_vec","last","sum_vec")]
for tid in ("nb_dev_window_span", "nb_window_span"):
    wins = 0; seeds = range(int(sys.argv[2]), int(sys.argv[2]) + 20)
    for s in seeds:
        t = D.build_task_instance(tid, s, "expr_test")
        ok = [c for c in cands if O.evaluate(c, t)["solved"]]
        wins += bool(ok)
    print(tid, "solved by a V0-only program on", wins, "of 20 seeds; example:", json.dumps(ok[0]) if ok else None)

# Regime transitions (V5 LATCH_TRANSITIONS) in V0 only: latch scan, piped into a change counter.
latch = {"kind": "SEQ_SCAN", "init": "const_0", "emit": "vec",
         "step_ast": {"op": "if_ge", "args": ["x", "p", 1, {"op": "if_ge", "args": [{"op": "neg", "args": ["p"]}, "x", 0, "acc"]}]}}
count = {"kind": "SEQ_SCAN", "init": "const_0", "emit": "last",
         "step_ast": {"op": "add", "args": ["acc", {"op": "if_neq", "args": ["x", "prev_x", 1, 0]}]}}
regime = {"kind": "TWO_STAGE_COMP", "stage1": latch, "combiner": "pipe_direct", "stage2": count}
for tid in ("nb_dev_regime", "nb_seg_regime"):
    r = [O.evaluate(regime, D.build_task_instance(tid, s, "expr_test")) for s in range(int(sys.argv[2]), int(sys.argv[2]) + 20)]
    print(tid, "V0-only latch program solves", sum(x["solved"] for x in r), "of 20; stages:", sorted({x["stage"] for x in r}))

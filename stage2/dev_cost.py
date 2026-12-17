import sys, json, time
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
from cain.meta_v3 import newbench as NB
from cain.ksr81r import domains as D
import generic_inventor as G
tids = sys.argv[3].split(","); seeds = range(int(sys.argv[4]), int(sys.argv[4]) + int(sys.argv[5]))
for tid in tids:
    for s in seeds:
        t0 = time.time(); t = D.build_task_instance(tid, s, "genesis_dev")
        p, ops, st = G.invent(t, budget=int(sys.argv[6]))
        print(json.dumps({"task": tid, "seed": s, "status": st, "ops": ops, "sec": round(time.time()-t0,1),
                          "stage2": (p or {}).get("stage2", {}).get("step_ast") if p and "stage2" in p else None}), flush=True)

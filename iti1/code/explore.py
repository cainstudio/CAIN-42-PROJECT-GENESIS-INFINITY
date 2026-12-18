"""EXPLORATORY headroom scan (not confirmatory): dev curriculum only, dev seeds 650001+."""
import sys, os, json, copy, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = sys.argv[1]; sys.path.insert(0, R)
from cain.meta_v3 import runner as RN
from cain.ksr81r import domains as D
import strategy as S
CUR = [t for t in RN.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"]
B = int(sys.argv[2]); seeds = [int(x) for x in sys.argv[3].split(",")]
def V(**kw):
    s = copy.deepcopy(S.G0)
    for k, v in kw.items(): s[k] = v
    return s
variants = {
 "G0": S.G0,
 "+pipes": V(phases=["head","pipe_abs","pipe_xz","pipe_zx","maxzx","diff"], shares=[1,1,1,1,1,1]),
 "+inits4": V(inits=list(S.ALL_INITS)),
 "+direct_first": V(phases=["direct","head","diff"], shares=[1,1,1]),
 "drop_const": V(prune={"drop_const": True, "drop_identity": True}),
 "diff_first": V(phases=["diff","head"], shares=[1,1]),
}
for name, st in variants.items():
    S.validate(st); sol = 0; ops = 0; n = 0; per = {}; t0 = time.time()
    for s in seeds:
        for t in CUR:
            task = D.build_task_instance(t, s, "iti1_explore")
            p, o, status, ph = S.invent(st, task, B)
            sol += p is not None; ops += o; n += 1; per[t] = per.get(t, 0) + (p is not None)
    print(json.dumps({"variant": name, "solve": round(sol/n, 3), "ops": ops, "sec": round(time.time()-t0), "per_task": per}), flush=True)

"""Build improver generations G0 -> G1 -> G2 by the inventor's own learning on the SO-2 discovery
curriculum (non-graph tasks). Writes JSON per generation. usage: lineage.py RERUN OUTDIR BUDGET SEEDS_G0 SEEDS_G1"""
import sys, json, time, hashlib
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/../inf1")
from cain.meta_v3 import runner as R
from cain.ksr81r import domains as D
import inventor as I
out, B = sys.argv[2], int(sys.argv[3])
CUR = [t for t in R.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"]
def round_(prior, seeds, tag):
    solved, rows, ops = [], [], 0
    for s in seeds:
        for t in CUR:
            task = D.build_task_instance(t, s, "inf1_curriculum")
            t0 = time.time(); p, o, st = I.invent(task, B, prior=prior); ops += o
            rows.append({"gen": tag, "task": t, "seed": s, "status": st, "ops": o, "sec": round(time.time()-t0, 2)})
            print(json.dumps(rows[-1]), flush=True)
            if p: solved.append(p)
    return solved, rows, ops
gens = {"G0": {"prior": None}}
prior = None
for tag, seeds, nxt in (("G0", sys.argv[4], "G1"), ("G1", sys.argv[5], "G2")):
    sd = [int(x) for x in seeds.split(",")]
    solved, rows, ops = round_(prior, sd, tag)
    prior = I.learn(prior, solved)
    gens[tag].update(learn_seeds=sd, learn_ops=ops, inventions=len(solved), attempts=len(rows))
    gens[nxt] = {"prior": prior, "parent": tag}
for g in gens.values():
    g["prior_sha256"] = hashlib.sha256(json.dumps(g["prior"], sort_keys=True).encode()).hexdigest() if g["prior"] else None
json.dump(gens, open(out, "w"), indent=1, sort_keys=True)
print("SUMMARY", json.dumps({k: {kk: v for kk, v in g.items() if kk != "prior"} for k, g in gens.items()}))

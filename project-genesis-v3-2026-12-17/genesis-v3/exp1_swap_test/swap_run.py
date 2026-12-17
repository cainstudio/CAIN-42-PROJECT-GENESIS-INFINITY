"""GENESIS V3 Experiment One: improver swap test runner.
Reuses the FROZEN inventor and held-out tasks; the only difference between arms is the prior (and,
for the COMPUTE arm, an equal-compute budget). usage:
  swap_run.py RERUN LINEAGE_JSON SEEDS_FILE OUT_JSONL BUDGET [AMORTIZE_OVER_NTASKS]
Row per (arm, seed, task): arm, seed, task, family, solved, status, ops, cpu_s, wall_s, program_sha256."""
import sys, json, time, hashlib, resource, random, os
RERUN = sys.argv[1]
sys.path.insert(0, RERUN)
# Frozen inf1 modules (inventor.py, heldout_tasks.py): point INF1_DIR at the frozen repo checkout.
sys.path.insert(0, os.environ.get("INF1_DIR", "inf1"))
from cain.ksr81r import domains as D
import inventor as I, heldout_tasks as H

L = json.load(open(sys.argv[2]))
seeds = [int(x) for x in open(sys.argv[3]).read().split()]
OUT = sys.argv[4]; B = int(sys.argv[5])
NT = int(sys.argv[6]) if len(sys.argv) > 6 else len(H.IDS)

learn_ops = L["G0"]["learn_ops"]
delta = round(learn_ops / (len(seeds) * NT))
P1 = L["G1"]["prior"]
ARMS = {
    "I0":       dict(prior=None, budget=B),
    "I1":       dict(prior=P1,   budget=B),
    "SHUFFLE":  dict(prior=I.shuffled(P1, 20261217), budget=B),
    "COMPUTE":  dict(prior=None, budget=B + delta),
}
spec = {s["id"]: s for s in H.SPECS}
done = set()
try:
    for l in open(OUT):
        r = json.loads(l); done.add((r["arm"], r["seed"], r["task"]))
except FileNotFoundError:
    pass
print(json.dumps({"delta_per_cell": delta, "compute_budget": B + delta,
                  "learn_ops": learn_ops, "P1_sha256": L["G1"]["prior_sha256"]}), flush=True)
out = open(OUT, "a")
for seed in seeds:
    for tid in H.IDS:
        task = D.build_task_instance(tid, seed, "swap_test")
        for arm, a in ARMS.items():
            if (arm, seed, tid) in done:
                continue
            c0, w0 = time.process_time(), time.time()
            p, ops, st = I.invent(task, a["budget"], prior=a["prior"])
            row = {"arm": arm, "seed": seed, "task": tid, "family": spec[tid]["family"],
                   "solved": st == "solved", "status": st, "ops": ops,
                   "cpu_s": round(time.process_time() - c0, 3),
                   "wall_s": round(time.time() - w0, 3),
                   "program_sha256": hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() if p else None}
            out.write(json.dumps(row) + "\n"); out.flush()
out.close()
print("PEAK_RSS_KB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

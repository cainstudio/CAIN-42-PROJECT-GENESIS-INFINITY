"""GENESIS-INF-1 held-out evaluation. usage: run_heldout.py RERUN LINEAGE_JSON SEEDS_FILE OUT_JSONL BUDGET
One JSONL row per (arm, seed, task): arm, seed, task, family, transfer, solved, ops, cpu_s, wall_s, program_sha256."""
import sys, json, time, hashlib, random, resource
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/../inf1")
from cain.ksr81r import domains as D
import inventor as I, heldout_tasks as H
L = json.load(open(sys.argv[2])); seeds = [int(x) for x in open(sys.argv[3]).read().split()]
out = open(sys.argv[4], "a"); B = int(sys.argv[5])
done = set()
try:
    for l in open(sys.argv[4]): r = json.loads(l); done.add((r["arm"], r["seed"], r["task"]))
except FileNotFoundError: pass
ARMS = {"G0": dict(prior=None), "G1": dict(prior=L["G1"]["prior"]), "G2": dict(prior=L["G2"]["prior"]),
        "SHUFFLED_G2": dict(prior=I.shuffled(L["G2"]["prior"], 20261217)), "RANDOM_ORDER": dict(prior=None, rnd=True)}
spec = {s["id"]: s for s in H.SPECS}
for seed in seeds:
    for tid in H.IDS:
        task = D.build_task_instance(tid, seed, "inf1_heldout")
        for arm, a in ARMS.items():
            if (arm, seed, tid) in done: continue
            rng = random.Random(f"inf1|order|{seed}|{tid}") if a.get("rnd") else None
            c0, w0 = time.process_time(), time.time()
            p, ops, st = I.invent(task, B, prior=a["prior"], order_rng=rng)
            row = {"arm": arm, "seed": seed, "task": tid, "family": spec[tid]["family"], "transfer": spec[tid]["transfer"],
                   "solved": st == "solved", "status": st, "ops": ops, "cpu_s": round(time.process_time() - c0, 3),
                   "wall_s": round(time.time() - w0, 3), "program_sha256": hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() if p else None}
            out.write(json.dumps(row) + "\n"); out.flush()
print("PEAK_RSS_KB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

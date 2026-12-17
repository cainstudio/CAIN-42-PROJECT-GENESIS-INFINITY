"""GENESIS-INF-1 matched improver test: each improver generation runs a learning round on the SAME
curriculum seeds. usage: run_improver.py RERUN LINEAGE_JSON SEEDS OUT_JSONL BUDGET
Row per (arm, seed, task): solved (= verified invention), ops, cpu_s, wall_s."""
import sys, json, time, resource
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/../inf1")
from cain.meta_v3 import runner as R
from cain.ksr81r import domains as D
import inventor as I
L = json.load(open(sys.argv[2])); seeds = [int(x) for x in sys.argv[3].split(",")]; out = open(sys.argv[4], "a"); B = int(sys.argv[5])
CUR = [t for t in R.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"]
for seed in seeds:
    for tid in CUR:
        task = D.build_task_instance(tid, seed, "inf1_improver_test")
        for arm in ("G0", "G1", "G2"):
            c0, w0 = time.process_time(), time.time()
            p, ops, st = I.invent(task, B, prior=L[arm]["prior"])
            out.write(json.dumps({"arm": arm, "seed": seed, "task": tid, "solved": st == "solved", "ops": ops,
                                  "cpu_s": round(time.process_time() - c0, 3), "wall_s": round(time.time() - w0, 3)}) + "\n"); out.flush()
print("PEAK_RSS_KB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

"""G0 strategy must equal INF-1's inventor exactly (program, ops, status) on dev cells, with and without a prior."""
import sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = sys.argv[1]; sys.path.insert(0, R); sys.path.insert(0, R + "/../inf1")
from cain.meta_v3 import runner as RN
from cain.ksr81r import domains as D
import inventor as I, strategy as S
L = json.load(open(sys.argv[2])); P1 = L["G1"]["prior"]
CUR = [t for t in RN.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"]
B = int(sys.argv[3]); seeds = [int(x) for x in sys.argv[4].split(",")]
n = bad = 0
for s in seeds:
    for t in CUR:
        task = D.build_task_instance(t, s, "iti1_equiv")
        for pr in (None, P1):
            a = I.invent(task, B, prior=pr); b = S.invent(S.G0, task, B, prior=pr)
            n += 1
            if (a[0], a[1], a[2]) != (b[0], b[1], b[2]):
                bad += 1; print("MISMATCH", s, t, pr is not None, a[1:3], b[1:3], flush=True)
print(f"cells={n} mismatches={bad}")

"""Check by FUNCTION (identity, bytecode, constants), not by id, that no INF-1 held-out task shares a
function with any curriculum task. usage: function_check.py RERUN"""
import sys, inspect, hashlib
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/../inf1")
from cain.meta_v3 import runner as R
from cain.ksr81r import domains as D
import heldout_tasks as H
def fp(f):
    c = f.__code__; return hashlib.sha256(c.co_code + repr(c.co_consts).encode()).hexdigest()
cur = {t: D.TASKS_BY_ID[t]["fn"] for t in R.DISCOVERY_IDS if D.TASKS_BY_ID[t]["domain"] != "graph"}
bad = []
for s in H.SPECS:
    for t, f in cur.items():
        if s["fn"] is f or fp(s["fn"]) == fp(f): bad.append((s["id"], t))
print("curriculum functions:", len(cur), "held-out functions:", len(H.SPECS))
print("shared functions (identity or bytecode+constants):", bad or "NONE")

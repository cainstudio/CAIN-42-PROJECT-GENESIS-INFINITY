"""SELFMOD-1 G0 equivalence check: does G0-as-strategy reproduce INF-1 inventor G0 exactly?

usage: equivalence_check.py RERUN INF1_DIR BUDGET SEED0 NSEEDS
Compares (solved, status, ops, program_sha256) between
    inf1/inventor.invent(task, B, prior=None)
and
    strategy_lang.run_strategy(G0_STRATEGY, task, B)
on development seeds. Any mismatch is printed and exits nonzero.
"""
import sys, json, hashlib

rerun = sys.argv[1]
inf1 = sys.argv[2]
B = int(sys.argv[3])
seed0 = int(sys.argv[4])
nseeds = int(sys.argv[5])

sys.path.insert(0, rerun)
sys.path.insert(0, inf1)
sys.path.insert(0, inf1 + "/../selfmod")

from cain.ksr81r import domains as D
import inventor as I
import heldout_tasks as H
import strategy_lang as SL


def sha(p):
    return hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() if p else None


mismatches = 0
cells = 0
for tid in H.IDS:
    for s in range(seed0, seed0 + nseeds):
        task = D.build_task_instance(tid, s, "selfmod_g0_equiv")
        p1, o1, st1 = I.invent(task, B, prior=None)
        p2, o2, st2 = SL.run_strategy(SL.G0_STRATEGY, task, B)
        cells += 1
        ok = (st1 == st2) and (o1 == o2) and (sha(p1) == sha(p2))
        if not ok:
            mismatches += 1
            print(f"MISMATCH {tid} seed={s}: INF1({st1},{o1},{sha(p1)}) vs "
                  f"G0({st2},{o2},{sha(p2)})")

print(f"cells={cells} mismatches={mismatches}")
sys.exit(1 if mismatches else 0)

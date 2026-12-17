"""GENESIS V3 Experiment One scorer. Stdlib only; imports no CAIN code.
Recomputes all preregistered contrasts from raw swap rows. usage: swap_score.py OUT_JSONL SEEDS_FILE"""
import sys, json, math, random, statistics as st

NB, BSEED, ALPHA = 10000, 20261217, 0.05
H10 = "inf_h10_cross_up_p"
ARMS = ["I0", "I1", "SHUFFLE", "COMPUTE"]

rows = [json.loads(l) for l in open(sys.argv[1])]
seeds = [int(x) for x in open(sys.argv[2]).read().split()]
cell = {}
for r in rows:
    k = (r["arm"], r["seed"], r["task"])
    if k in cell:
        sys.exit(f"duplicate cell {k}")
    cell[k] = r
tasks_all = sorted({r["task"] for r in rows})
tasks = [t for t in tasks_all if t != H10]
for a in ARMS:
    for s in seeds:
        for t in tasks_all:
            if (a, s, t) not in cell:
                sys.exit(f"missing cell {(a, s, t)}")


def solved(a, s, t): return 1.0 if cell[(a, s, t)]["solved"] else 0.0
B = 60000  # base swap-test budget; the E contrast is I1 vs I0, both budget 60000
def lops(a, s, t): return math.log2(max(1, min(cell[(a, s, t)]["ops"], B)))


def boot2(f):
    est = st.mean(f(s, t) for s in seeds for t in tasks)
    rng = random.Random(BSEED)
    v = []
    for _ in range(NB):
        ss = [rng.choice(seeds) for _ in seeds]
        tt = [rng.choice(tasks) for _ in tasks]
        v.append(st.mean(f(s, t) for s in ss for t in tt))
    v.sort()
    return est, v


def low(v): return v[int(ALPHA * NB)]
def hi(v): return v[int((1 - ALPHA) * NB) - 1]
def p_le0(v): return (sum(1 for x in v if x <= 0) + 1) / (NB + 1)
def p_ge0(v): return (sum(1 for x in v if x >= 0) + 1) / (NB + 1)

res = {"n_seeds": len(seeds), "primary_tasks": tasks, "status": "PILOT_DEVELOPMENT_SEEDS"}
for name, a, b in (("D1_I1_I0", "I1", "I0"), ("D2_I1_SHUFFLE", "I1", "SHUFFLE"), ("D3_I1_COMPUTE", "I1", "COMPUTE")):
    f = lambda s, t, a=a, b=b: solved(a, s, t) - solved(b, s, t)
    e, v = boot2(f)
    res[name] = dict(contrast=f"{a}-{b}", estimate=round(e, 4), low95=round(low(v), 4),
                     high95=round(hi(v), 4), p_le0=p_le0(v))

f = lambda s, t: lops("I1", s, t) - lops("I0", s, t)
e, v = boot2(f)
res["E_log2ops_I1_I0"] = dict(estimate=round(e, 4), low95=round(low(v), 4), high95=round(hi(v), 4), p_ge0=p_ge0(v))

both = [(s, t) for s in seeds for t in tasks if solved("I1", s, t) and solved("I0", s, t)]
res["E_both_solved"] = dict(cells=len(both),
    mean_log2ops=round(st.mean(lops("I1", s, t) - lops("I0", s, t) for s, t in both), 4) if both else None)

tot = lambda a: sum(cell[(a, s, t)]["ops"] for s in seeds for t in tasks)
res["ops_ratio_I1_I0"] = round(tot("I1") / tot("I0"), 4)
res["ops_rule_ok"] = res["ops_ratio_I1_I0"] <= 1.5
res["per_arm"] = {a: dict(solve=round(st.mean(solved(a, s, t) for s in seeds for t in tasks), 4),
                          cap_rate=round(st.mean(1.0 if cell[(a, s, t)]["status"] == "budget" else 0.0 for s in seeds for t in tasks), 4))
                  for a in ARMS}
res["per_task"] = {t: {a: round(st.mean(solved(a, s, t) for s in seeds), 3) for a in ARMS} for t in tasks_all}
json.dump(res, sys.stdout, indent=1)

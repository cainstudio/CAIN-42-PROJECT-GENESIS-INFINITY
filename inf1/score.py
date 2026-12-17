"""GENESIS-INF-1 scorer A (this session). Stdlib only, imports no CAIN code.
usage: score.py heldout.jsonl improver.jsonl seeds.txt  -> JSON verdicts on stdout"""
import sys, json, math, random, statistics as st

B = 60000
H10 = "inf_h10_cross_up_p"
ARMS = ["G0", "G1", "G2", "SHUFFLED_G2", "RANDOM_ORDER"]
NB, BSEED, ALPHA = 10000, 20261217, 0.05

held = [json.loads(l) for l in open(sys.argv[1])]
imp = [json.loads(l) for l in open(sys.argv[2])]
seeds = [int(x) for x in open(sys.argv[3]).read().split()]
cell = {}
for r in held:
    k = (r["arm"], r["seed"], r["task"])
    if k in cell:
        sys.exit(f"duplicate cell {k}")
    cell[k] = r
tasks_all = sorted({r["task"] for r in held})
tasks = [t for t in tasks_all if t != H10]
for a in ARMS:
    for s in seeds:
        for t in tasks_all:
            if (a, s, t) not in cell:
                sys.exit(f"missing cell {(a, s, t)}")
if len(tasks) != 11 or len(seeds) != 20:
    sys.exit(f"wrong grid: {len(tasks)} tasks, {len(seeds)} seeds")


def solved(a, s, t): return 1.0 if cell[(a, s, t)]["solved"] else 0.0
def lops(a, s, t): return math.log2(max(1, min(cell[(a, s, t)]["ops"], B)))


def boot2(f):
    """two-way bootstrap (seeds x tasks) of the mean of f(s, t). Returns (estimate, sorted draws)."""
    est = st.mean(f(s, t) for s in seeds for t in tasks)
    rng = random.Random(BSEED)
    vals = []
    for _ in range(NB):
        ss = [rng.choice(seeds) for _ in seeds]
        tt = [rng.choice(tasks) for _ in tasks]
        vals.append(st.mean(f(s, t) for s in ss for t in tt))
    vals.sort()
    return est, vals


def lower(v): return v[int(ALPHA * NB)]
def upper(v): return v[int((1 - ALPHA) * NB) - 1]
def p_le0(v): return (sum(1 for x in v if x <= 0) + 1) / (NB + 1)
def p_ge0(v): return (sum(1 for x in v if x >= 0) + 1) / (NB + 1)


def seed_boot(xs):
    rng = random.Random(BSEED)
    return sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(NB))


def holm(d):
    ps = sorted(d.items(), key=lambda kv: kv[1]["p"])
    ok = True
    for i, (k, v) in enumerate(ps):
        ok = ok and v["p"] <= ALPHA / (len(ps) - i)
        v["holm_ok"] = ok
        v["pass"] = ok and v["threshold_ok"] and v["bound_ok"]


res = {"n_seeds": len(seeds), "primary_tasks": tasks}
I = {}
for name, a, b in (("I1", "G1", "G0"), ("I2", "G2", "SHUFFLED_G2")):
    f = lambda s, t, a=a, b=b: solved(a, s, t) - solved(b, s, t)
    e, v = boot2(f)
    I[name] = dict(contrast=f"{a}-{b}", estimate=round(e, 4), lower95=round(lower(v), 4), p=p_le0(v),
                   threshold_ok=e >= 1 / 11, bound_ok=lower(v) > 0)
holm(I)
M = {}
f = lambda s, t: lops("G1", s, t) - lops("G0", s, t)
e, v = boot2(f)
M["M1"] = dict(contrast="log2 ops G1-G0 (held-out, 11 tasks)", estimate=round(e, 4), upper95=round(upper(v), 4), p=p_ge0(v),
               threshold_ok=e <= -1, bound_ok=upper(v) < 0)


def m2(rows_by_seed, sds):
    lr = []
    for s in sds:
        (i1, o1), (i0, o0) = rows_by_seed[("G1", s)], rows_by_seed[("G0", s)]
        lr.append(math.log(((i1 + 0.5) / o1) / ((i0 + 0.5) / o0)))
    v = seed_boot(lr)
    return math.exp(st.mean(lr)), v


hb = {}
for (a_, s_, t_), r in cell.items():
    if t_ in tasks:
        x = hb.setdefault((a_, s_), [0, 0]); x[0] += r["solved"]; x[1] += r["ops"]
g, v = m2(hb, seeds)
M["M2"] = dict(contrast="verified inventions per 100k ops G1/G0 (held-out, geometric mean of per-seed ratios, +0.5)",
               estimate=round(g, 4), lower95_logratio=round(lower(v), 4), p=p_le0(v), threshold_ok=g >= 1.5, bound_ok=lower(v) > 0)
holm(M)
res["intelligence"] = I
res["improver"] = M
by = {}
for r in imp:
    x = by.setdefault((r["arm"], r["seed"]), [0, 0]); x[0] += r["solved"]; x[1] += r["ops"]
iseeds = sorted({r["seed"] for r in imp})
g, v = m2(by, iseeds)
res["secondary_M2_curriculum_in_distribution"] = dict(estimate=round(g, 4), lower95_logratio=round(lower(v), 4))
both = [(s, t) for s in seeds for t in tasks if solved("G1", s, t) and solved("G0", s, t)]
res["secondary_M1_both_solved"] = dict(cells=len(both), mean_log2_ops=round(st.mean(lops("G1", s, t) - lops("G0", s, t) for s, t in both), 4) if both else None)
tot = lambda a: sum(cell[(a, s, t)]["ops"] for s in seeds for t in tasks)
res["ops_ratio_G1_G0"] = round(tot("G1") / tot("G0"), 4)
res["ops_rule_ok"] = res["ops_ratio_G1_G0"] <= 1.5
g1 = I["I1"]["pass"] and res["ops_rule_ok"]
g2 = M["M1"]["pass"] and M["M2"]["pass"] and res["ops_rule_ok"]   # compute rule applies to Gate 1 and Gate 2
res["gate1_intelligence"] = g1
res["gate2_improver"] = g2
res["G1_label"] = "DUAL" if g1 and g2 else ("INTELLIGENCE_ONLY" if g1 else ("IMPROVER_ONLY" if g2 else "NO_IMPROVEMENT"))
# secondary, no gates
sec = {}
for a, b in (("G2", "G1"), ("G1", "RANDOM_ORDER"), ("G2", "G0")):
    f = lambda s, t, a=a, b=b: solved(a, s, t) - solved(b, s, t)
    e, v = boot2(f)
    g = lambda s, t, a=a, b=b: lops(a, s, t) - lops(b, s, t)
    e2, v2 = boot2(g)
    sec[f"{a}-{b}"] = dict(solve=round(e, 4), solve_lower95=round(lower(v), 4), log2ops=round(e2, 4), log2ops_upper95=round(upper(v2), 4))
res["secondary"] = sec
# Compounding (secondary, no gate): G2 v G1, unadjusted one-sided p <= 0.05 plus the same point and bound thresholds.
C = {}
f = lambda s, t: solved("G2", s, t) - solved("G1", s, t)
e, v = boot2(f)
C["I3"] = dict(estimate=round(e, 4), lower95=round(lower(v), 4), p=p_le0(v)); C["I3"]["pass"] = e >= 1 / 11 and lower(v) > 0 and C["I3"]["p"] <= ALPHA
f = lambda s, t: lops("G2", s, t) - lops("G1", s, t)
e, v = boot2(f)
C["M3"] = dict(estimate=round(e, 4), upper95=round(upper(v), 4), p=p_ge0(v)); C["M3"]["pass"] = e <= -1 and upper(v) < 0 and C["M3"]["p"] <= ALPHA
hb2 = {(("G1" if a_ == "G2" else "G0"), s_): x for (a_, s_), x in hb.items() if a_ in ("G1", "G2")}
g, v = m2(hb2, seeds)
C["M4"] = dict(estimate=round(g, 4), lower95_logratio=round(lower(v), 4), p=p_le0(v)); C["M4"]["pass"] = g >= 1.5 and lower(v) > 0 and C["M4"]["p"] <= ALPHA
C["label"] = "COMPOUNDING" if (C["I3"]["pass"] and C["M3"]["pass"] and C["M4"]["pass"]) else "NOT_COMPOUNDING (plateau or regression on at least one test)"
res["compounding_G2_v_G1"] = C
res["per_arm"] = {a: dict(solve=round(st.mean(solved(a, s, t) for s in seeds for t in tasks), 4),
                          cap_rate=round(st.mean(1.0 if cell[(a, s, t)]["status"] == "budget" else 0.0 for s in seeds for t in tasks), 4),
                          cpu_s=round(sum(cell[(a, s, t)]["cpu_s"] for s in seeds for t in tasks_all), 1),
                          h10_solve=round(st.mean(solved(a, s, H10) for s in seeds), 4)) for a in ARMS}
res["per_task"] = {t: {a: round(st.mean(solved(a, s, t) for s in seeds), 3) for a in ARMS} for t in tasks_all}
res["improver_arms_curriculum"] = {a: dict(inventions=sum(by[(a, s)][0] for s in iseeds), ops=sum(by[(a, s)][1] for s in iseeds)) for a in ("G0", "G1", "G2")}
json.dump(res, sys.stdout, indent=1)

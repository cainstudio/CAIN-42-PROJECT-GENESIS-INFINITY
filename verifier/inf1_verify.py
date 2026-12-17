#!/usr/bin/env python3
"""GENESIS-INF-1 study check, written from inf1/PLAN.md only (the text at commit 4f30b65), without reading
either scorer's code. Standard library only; imports no CAIN module.

It is a THIRD path, not a scorer: it checks the raw files and recomputes the primary statistics.
Bootstrap bounds use its own resampling stream, so they can differ from the scorers' in the last digits;
point estimates, p-value ordering and verdicts must agree.

Usage: python3 -I inf1_verify.py REPO_ROOT [--json OUT]
  REPO_ROOT = a clone of CAIN-42-PROJECT-GENESIS-INFINITY with inf1/results/ present.
"""
import argparse, hashlib, json, math, os, random, subprocess, sys, datetime

B = 60000
ARMS = ["G0", "G1", "G2", "SHUFFLED_G2", "RANDOM_ORDER"]
TWIN = "inf_h10_cross_up_p"
HELDOUT_SHA = "2faf061e036b5ceb8a3fe77be715ec50d70cefca70a8767df61419bfb70bfc97"
DRAND_ROUND = 6736165
DRAND_GENESIS, DRAND_PERIOD = 1595431050, 30  # drand default ("mainnet") chain 8990e7a9...
IMPROVER_SEEDS = list(range(630001, 630011))
NBOOT, RSEED = 10000, 20261217
OUT = []

def rec(sec, cid, ok, det=""):
    OUT.append((sec, cid, ok if isinstance(ok, str) else ("PASS" if ok else "FAIL"), det))

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def jl(p): return [json.loads(l) for l in open(p) if l.strip()]

def derive_seeds(randomness_hex, n=20):
    rnd = bytes.fromhex(randomness_hex); out = []; i = 0
    while len(out) < n:
        h = hashlib.sha256(b"inf1" + rnd + i.to_bytes(4, "big")).digest()
        s = int.from_bytes(h[:4], "big") % 90000 + 700000
        if s not in out: out.append(s)
        i += 1
    return out

def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; f = math.floor(k); c = math.ceil(k)
    return xs[f] if f == c else xs[f] + (xs[c] - xs[f]) * (k - f)

def holm(ps, alpha=0.05):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); passed = [False] * len(ps)
    for r, i in enumerate(order):
        if ps[i] <= alpha / (len(ps) - r): passed[i] = True
        else: break
    return passed

def twoway(diff, seeds, tasks, rng):
    """diff[(seed, task)] -> bootstrap means, resampling seeds and tasks independently."""
    boots = []
    for _ in range(NBOOT):
        ss = [rng.choice(seeds) for _ in seeds]; tt = [rng.choice(tasks) for _ in tasks]
        boots.append(sum(diff[(s, t)] for s in ss for t in tt) / (len(ss) * len(tt)))
    return boots

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--json"); a = ap.parse_args()
    R = a.root; I = os.path.join(R, "inf1"); RES = os.path.join(I, "results")

    # ---------------- integrity
    rec("INTEGRITY", "heldout_tasks.py hash", sha(os.path.join(I, "heldout_tasks.py")) == HELDOUT_SHA)
    man = os.path.join(R, "MANIFEST_INF1_PLAN.sha256")
    if os.path.exists(man):
        bad = [l.split()[1] for l in open(man) if l.strip() and (not os.path.exists(os.path.join(I, l.split()[1])) or sha(os.path.join(I, l.split()[1])) != l.split()[0])]
        rec("INTEGRITY", "frozen plan files (MANIFEST_INF1_PLAN.sha256)", not bad, "changed: %s" % bad if bad else "all match")
    rawsum = os.path.join(RES, "RAW_SHA256.txt")
    if os.path.exists(rawsum):
        bad = []
        for l in open(rawsum):
            h, n = l.split(None, 1); p = os.path.join(I, n.strip())
            if not os.path.exists(p) or sha(p) != h: bad.append(n.strip())
        rec("INTEGRITY", "raw outputs (RAW_SHA256.txt)", not bad, "changed/missing: %s" % bad if bad else "all match")
    else:
        rec("INTEGRITY", "raw outputs (RAW_SHA256.txt)", False, "missing")

    round_time = datetime.datetime.fromtimestamp(DRAND_GENESIS + (DRAND_ROUND - 1) * DRAND_PERIOD, datetime.timezone.utc)
    dr = json.load(open(os.path.join(RES, "drand_%d.json" % DRAND_ROUND)))
    rnd_ok = dr.get("round") == DRAND_ROUND and hashlib.sha256(bytes.fromhex(dr["signature"])).hexdigest() == dr["randomness"]
    rec("INTEGRITY", "drand round + randomness = sha256(signature)", rnd_ok, "round %s at %s (BLS signature itself not checked: needs pairing crypto)" % (dr.get("round"), round_time.isoformat()))
    seeds_file = [int(x) for x in open(os.path.join(RES, "seeds.txt")).read().split()]
    want = derive_seeds(dr["randomness"])
    rec("INTEGRITY", "seed derivation from drand", seeds_file == want, "%d seeds; recomputed from plan formula" % len(want))

    # plan, scorer records and amendments must all be committed before the seed round existed
    try:
        log = subprocess.run(["git", "-C", R, "log", "--format=%H %cI %s", "--", "inf1/PLAN.md", "inf1/SCORERS.md", "inf1/score.py", "MANIFEST_INF1_PLAN.sha256"],
                             capture_output=True, text=True).stdout.strip().splitlines()
        late = []
        for l in log:
            h, t, s = l.split(" ", 2)
            ct = datetime.datetime.fromisoformat(t.replace("Z", "+00:00"))
            if ct >= round_time and not s.lower().startswith(("inf-1 results", "results")): late.append("%s %s %s" % (h[:7], t, s[:50]))
        rec("INTEGRITY", "plan/scorer commits before seed round", not late, "%d commits checked; after round: %s" % (len(log), late or "none"))
    except Exception as e:
        rec("INTEGRITY", "plan/scorer commits before seed round", "SKIP", "git not available: %s" % e)

    lin = json.load(open(os.path.join(RES, "lineage.json")))
    for g in ("G1", "G2"):
        p = lin[g]["prior"]
        ok = hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() == lin[g]["prior_sha256"]
        rec("INTEGRITY", "prior %s hash" % g, ok, lin[g]["prior_sha256"][:12])
    rec("INTEGRITY", "lineage parents G1<-G0, G2<-G1", lin["G1"].get("parent") == "G0" and lin["G2"].get("parent") == "G1")
    g1, g2 = lin["G1"]["prior"], lin["G2"]["prior"]
    rec("INTEGRITY", "P2 = P1 + G1's counts (never smaller)", all(g2.get(k, 0) >= v for k, v in g1.items()), "%d keys -> %d keys" % (len(g1), len(g2)))

    H = jl(os.path.join(RES, "heldout.jsonl"))
    tasks_all = sorted({r["task"] for r in H}); seeds = sorted({r["seed"] for r in H})
    cells = {(r["arm"], r["seed"], r["task"]) for r in H}
    grid_ok = len(H) == len(cells) == len(ARMS) * len(seeds_file) * 12 and set(seeds) == set(seeds_file) and {r["arm"] for r in H} == set(ARMS)
    rec("INTEGRITY", "held-out grid complete (5 arms x 20 seeds x 12 tasks)", grid_ok, "%d rows, %d unique cells, %d tasks" % (len(H), len(cells), len(tasks_all)))
    over = [r for r in H if r["ops"] > B and r["solved"]]
    rec("SCIENCE", "no solve beyond the 60,000-op budget", not over, "%d solved cells above budget" % len(over))
    rec("SCIENCE", "solved cells carry a program hash", all(r.get("program_sha256") for r in H if r["solved"]))
    M = jl(os.path.join(RES, "improver.jsonl"))
    mcells = {(r["arm"], r["seed"], r["task"]) for r in M}
    rec("INTEGRITY", "improver grid complete (G0,G1,G2 x 10 seeds x 13 tasks)", len(M) == len(mcells) == 3 * 10 * 13 and sorted({r["seed"] for r in M}) == IMPROVER_SEEDS)

    # ---------------- statistics (plan section 7)
    prim = [t for t in tasks_all if t != TWIN]
    rec("SCIENCE", "primary set = 11 tasks without the catalog twin", len(prim) == 11 and TWIN in tasks_all)
    cell = {(r["arm"], r["seed"], r["task"]): r for r in H}
    S = lambda arm, s, t: 1.0 if cell[(arm, s, t)]["solved"] else 0.0
    E = lambda arm, s, t: math.log2(max(1, min(cell[(arm, s, t)]["ops"], B)))
    rng = random.Random(RSEED)
    res = {}

    def solve_test(name, x, y):
        d = {(s, t): S(x, s, t) - S(y, s, t) for s in seeds for t in prim}
        est = sum(d.values()) / len(d); bt = twoway(d, seeds, prim, rng)
        p = (sum(1 for b in bt if b <= 0) + 1) / (NBOOT + 1)
        res[name] = {"estimate": est, "lower95": pct(bt, 0.05), "p": p, "point_ok": est >= 1 / 11 - 1e-12}
    def cost_test(name, x, y):
        d = {(s, t): E(x, s, t) - E(y, s, t) for s in seeds for t in prim}
        est = sum(d.values()) / len(d); bt = twoway(d, seeds, prim, rng)
        p = (sum(1 for b in bt if b >= 0) + 1) / (NBOOT + 1)
        both = [d[(s, t)] for s in seeds for t in prim if cell[(x, s, t)]["solved"] and cell[(y, s, t)]["solved"]]
        res[name] = {"estimate": est, "upper95": pct(bt, 0.95), "p": p, "point_ok": est <= -1 + 1e-12,
                     "both_solved_mean": (sum(both) / len(both)) if both else None, "both_solved_n": len(both)}
    def rate_test(name, x, y, rows=None, seedlist=None, tasklist=None):
        rows = rows or cell; seedlist = seedlist or seeds; tasklist = tasklist or prim
        lr = []
        for s in seedlist:
            def rate(arm):
                inv = sum(1 for t in tasklist if rows[(arm, s, t)]["solved"]) + 0.5
                ops = sum(max(1, rows[(arm, s, t)]["ops"]) for t in tasklist)
                return inv / ops * 1e5
            lr.append(math.log(rate(x) / rate(y)))
        est = sum(lr) / len(lr); bt = []
        for _ in range(NBOOT):
            smp = [rng.choice(lr) for _ in lr]; bt.append(sum(smp) / len(smp))
        p = (sum(1 for b in bt if b <= 0) + 1) / (NBOOT + 1)
        res[name] = {"geomean_ratio": math.exp(est), "log_lower95": pct(bt, 0.05), "p": p, "point_ok": math.exp(est) >= 1.5 - 1e-12}

    solve_test("I1 G1-G0", "G1", "G0"); solve_test("I2 G2-SHUFFLED_G2", "G2", "SHUFFLED_G2")
    cost_test("M1 G1-G0 log2 ops", "G1", "G0"); rate_test("M2 G1/G0 inventions per ops", "G1", "G0")
    solve_test("I3 G2-G1 (secondary)", "G2", "G1"); cost_test("M3 G2-G1 (secondary)", "G2", "G1"); rate_test("M4 G2/G1 (secondary)", "G2", "G1")
    solve_test("G1-RANDOM_ORDER (secondary)", "G1", "RANDOM_ORDER")
    mcell = {(r["arm"], r["seed"], r["task"]): r for r in M}; mtasks = sorted({r["task"] for r in M})
    rate_test("M2-curriculum G1/G0 (secondary, in-distribution)", "G1", "G0", mcell, IMPROVER_SEEDS, mtasks)

    tot = lambda arm: sum(min(cell[(arm, s, t)]["ops"], B) for s in seeds for t in prim)
    ratio = tot("G1") / tot("G0")
    rec("SCIENCE", "compute rule: held-out ops G1/G0 <= 1.5", ratio <= 1.5, "%.3f" % ratio)
    hi = holm([res["I1 G1-G0"]["p"], res["I2 G2-SHUFFLED_G2"]["p"]])
    hm = holm([res["M1 G1-G0 log2 ops"]["p"], res["M2 G1/G0 inventions per ops"]["p"]])
    i1 = hi[0] and res["I1 G1-G0"]["point_ok"] and res["I1 G1-G0"]["lower95"] > 0
    i2 = hi[1] and res["I2 G2-SHUFFLED_G2"]["point_ok"] and res["I2 G2-SHUFFLED_G2"]["lower95"] > 0
    m1 = hm[0] and res["M1 G1-G0 log2 ops"]["point_ok"] and res["M1 G1-G0 log2 ops"]["upper95"] < 0
    m2 = hm[1] and res["M2 G1/G0 inventions per ops"]["point_ok"] and res["M2 G1/G0 inventions per ops"]["log_lower95"] > 0
    gate1 = i1 and ratio <= 1.5; gate2 = m1 and m2 and ratio <= 1.5
    def unadj(n, key):
        r = res[n]; b = r.get("lower95", r.get("log_lower95")) if key != "upper" else r["upper95"]
        return r["p"] <= 0.05 and r["point_ok"] and (b > 0 if key != "upper" else b < 0)
    comp = unadj("I3 G2-G1 (secondary)", "lower") and unadj("M3 G2-G1 (secondary)", "upper") and unadj("M4 G2/G1 (secondary)", "lower")
    verdicts = {"I1": i1, "I2": i2, "M1": m1, "M2": m2, "GATE_1_intelligence": gate1, "GATE_2_improver": gate2,
                "GATE_3_dual": gate1 and gate2, "compounding_G2_over_G1": comp}
    for k, v in res.items():
        rec("RESULT", k, "INFO", ", ".join("%s=%s" % (kk, ("%.4f" % vv) if isinstance(vv, float) else vv) for kk, vv in v.items()))
    for k, v in verdicts.items():
        rec("RESULT", "verdict " + k, "INFO", "PASS" if v else "NOT MET")
    # per family / transfer label, and cap rate (secondary, descriptive)
    for key in ("family", "transfer"):
        for lab in sorted({cell[("G0", seeds[0], t)][key] for t in prim}):
            ts = [t for t in prim if cell[("G0", seeds[0], t)][key] == lab]
            rec("RESULT", "solve by %s=%s" % (key, lab), "INFO", ", ".join("%s %.3f" % (arm, sum(S(arm, s, t) for s in seeds for t in ts) / (len(seeds) * len(ts))) for arm in ARMS))
    rec("RESULT", "cap rate (cells ending at budget)", "INFO", ", ".join("%s %.3f" % (arm, sum(1 for s in seeds for t in prim if cell[(arm, s, t)]["ops"] >= B) / (len(seeds) * len(prim))) for arm in ARMS))
    twin = {arm: sum(S(arm, s, TWIN) for s in seeds) / len(seeds) for arm in ARMS}
    rec("RESULT", "catalog twin %s (reported apart)" % TWIN, "INFO", ", ".join("%s %.2f" % kv for kv in twin.items()))

    for sec, cid, st, det in OUT: print("%-9s %-5s %-50s %s" % (sec, st, cid, det))
    fail = any(o[2] == "FAIL" for o in OUT)
    print("\nCHECKS: %s" % ("FAIL" if fail else "PASS"))
    if a.json:
        json.dump({"checks": [dict(zip(("section", "check", "status", "detail"), o)) for o in OUT], "results": res, "verdicts": verdicts,
                   "compute_ratio_G1_G0": ratio}, open(a.json, "w"), indent=1)
    sys.exit(1 if fail else 0)

if __name__ == "__main__":
    main()

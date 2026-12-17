"""GENESIS-INF-1 scorer B (session cbace5). Written from inf1/PLAN.md only; never read scorer A (inf1/score.py).
Stdlib only. Usage: python3 -I score_inf1.py CONFIG.json results/heldout.jsonl [results/improver.jsonl]

Tests (PLAN section 7; final details as frozen):
  Intelligence family, Holm: I1 = S_G1 - S_G0, I2 = S_G2 - S_SHUFFLED_G2; S = per-seed mean of solved over primary tasks.
      pass: point >= min_effect, Holm reject of p = (#boot <= 0 + 1)/(R + 1).
  Improver family, Holm:
      M1 = mean_seed mean_task [log2(min(ops,B))_G1 - log2(min(ops,B))_G0]; pass: point <= -1 and Holm reject of
           p = (#boot >= 0 + 1)/(R + 1). Two-way bootstrap (seeds x tasks).
      M2 = per seed log(inv_G1 + c) - log(inv_G0 + c) of verified inventions per 100k ops; ratio = exp(mean).
           pass: ratio >= 1.5 and Holm reject of p = (#boot <= 0 + 1)/(R + 1). Seed-only bootstrap.
"""
import hashlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats2 import holm


def rows(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("{"):
                out.append(json.loads(line))
    return out


def grid(rs, arms, seeds, tasks):
    g, dup = {}, 0
    for r in rs:
        a, s, t = r["arm"], int(r["seed"]), r["task"]
        if a in arms and s in seeds and t in tasks:
            if (a, s, t) in g:
                dup += 1
            g[(a, s, t)] = r
    missing = [(a, s, t) for a in arms for s in seeds for t in tasks if (a, s, t) not in g]
    return g, dup, missing


def solved(r):
    v = r["solved"]
    if not isinstance(v, bool):
        raise ValueError(f"solved must be bool: {r}")
    return v


def boot2(stat, seeds, tasks, R, rng_seed):
    rng = random.Random(rng_seed)
    out = []
    for _ in range(R):
        out.append(stat([rng.choice(seeds) for _ in seeds], [rng.choice(tasks) for _ in tasks]))
    return out


def boot_seeds(vals, R, rng_seed):
    rng = random.Random(rng_seed)
    n = len(vals)
    return [sum(rng.choice(vals) for _ in range(n)) / n for _ in range(R)]


def pct(sorted_vals, q):
    k = min(len(sorted_vals) - 1, max(0, int(math.floor(q * len(sorted_vals)))))
    return sorted_vals[k]


def main():
    cfg = json.load(open(sys.argv[1]))
    held = rows(sys.argv[2])
    seeds, tasks, B, R, bs = cfg["seeds"], cfg["primary_tasks"], cfg["B"], cfg["resamples"], cfg["boot_seed"]
    alpha = cfg["alpha"]
    arms = ["G0", "G1", "G2", "SHUFFLED_G2", "RANDOM_ORDER"]
    g, dup, missing = grid(held, arms, seeds, tasks)
    out = {"scorer": "B (cbace5) score_inf1.py",
           "inputs": {p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in sys.argv[2:]},
           "n_rows_heldout": len(held), "n_duplicates": dup, "n_missing": len(missing), "missing": missing[:20]}
    if dup or missing:
        out["verdict"] = "REFUSED: held-out grid incomplete or duplicated"
        print(json.dumps(out, indent=1, sort_keys=True))
        sys.exit(1)

    def S(a, ss, tt):
        return sum(solved(g[(a, s, t)]) for s in ss for t in tt) / (len(ss) * len(tt))

    def E(a, s, t):
        return math.log2(min(max(int(g[(a, s, t)]["ops"]), 1), B))

    tests = {}
    for name, a, b in (("I1", "G1", "G0"), ("I2", "G2", "SHUFFLED_G2"), ("I3", "G2", "G1"), ("Isec_rand", "G1", "RANDOM_ORDER")):
        stat = (lambda a, b: lambda ss, tt: S(a, ss, tt) - S(b, ss, tt))(a, b)
        bt = sorted(boot2(stat, seeds, tasks, R, bs))
        tests[name] = {"a": a, "b": b, "point": stat(seeds, tasks), "lower95": pct(bt, alpha),
                       "p": (sum(1 for x in bt if x <= 0) + 1) / (R + 1)}

    for name, a, b in (("M1", "G1", "G0"), ("M3", "G2", "G1")):
        stat = (lambda a, b: lambda ss, tt: sum(E(a, s, t) - E(b, s, t) for s in ss for t in tt) / (len(ss) * len(tt)))(a, b)
        bt = sorted(boot2(stat, seeds, tasks, R, bs))
        tests[name] = {"a": a, "b": b, "point": stat(seeds, tasks), "upper95": pct(bt, 1 - alpha),
                       "p": (sum(1 for x in bt if x >= 0) + 1) / (R + 1)}
        both = [(s, t) for s in seeds for t in tasks if solved(g[(a, s, t)]) and solved(g[(b, s, t)])]
        tests[name]["secondary_solved_by_both"] = {
            "cells": len(both),
            "mean_log2_diff": (sum(E(a, s, t) - E(b, s, t) for s, t in both) / len(both)) if both else None}

    c = cfg["m2_continuity"]
    for name, a, b in (("M2", "G1", "G0"), ("M4", "G2", "G1")):
        logs = []
        for s in seeds:
            def rate(arm):
                inv = sum(solved(g[(arm, s, t)]) for t in tasks)
                ops = sum(int(g[(arm, s, t)]["ops"]) for t in tasks)
                return (inv + c) / (ops / 1e5)
            logs.append(math.log(rate(a)) - math.log(rate(b)))
        bt = sorted(boot_seeds(logs, R, bs))
        tests[name] = {"a": a, "b": b, "ratio": math.exp(sum(logs) / len(logs)), "lower95_log": pct(bt, alpha),
                       "p": (sum(1 for x in bt if x <= 0) + 1) / (R + 1)}

    ri = holm({"I1": tests["I1"]["p"], "I2": tests["I2"]["p"]}, alpha)
    rm = holm({"M1": tests["M1"]["p"], "M2": tests["M2"]["p"]}, alpha)
    me = cfg["min_effect_I"]
    for k in ("I1", "I2"):
        tests[k]["holm_reject"] = ri[k]
        tests[k]["pass"] = ri[k] and tests[k]["point"] >= me and tests[k]["lower95"] > 0
    tests["M1"]["holm_reject"], tests["M2"]["holm_reject"] = rm["M1"], rm["M2"]
    tests["M1"]["pass"] = rm["M1"] and tests["M1"]["point"] <= -1 and tests["M1"]["upper95"] < 0
    tests["M2"]["pass"] = rm["M2"] and tests["M2"]["ratio"] >= 1.5 and tests["M2"]["lower95_log"] > 0
    # secondary G2-G1: same thresholds, unadjusted, no gate
    tests["I3"]["meets_thresholds"] = tests["I3"]["point"] >= me and tests["I3"]["lower95"] > 0 and tests["I3"]["p"] <= alpha
    tests["M3"]["meets_thresholds"] = tests["M3"]["point"] <= -1 and tests["M3"]["upper95"] < 0 and tests["M3"]["p"] <= alpha
    tests["M4"]["meets_thresholds"] = tests["M4"]["ratio"] >= 1.5 and tests["M4"]["lower95_log"] > 0 and tests["M4"]["p"] <= alpha

    tot = {a: sum(int(g[(a, s, t)]["ops"]) for s in seeds for t in tasks) for a in arms}
    cap = {a: sum(1 for s in seeds for t in tasks if int(g[(a, s, t)]["ops"]) >= B) / (len(seeds) * len(tasks)) for a in arms}
    rate = {a: S(a, seeds, tasks) for a in arms}
    ops_ok = tot["G1"] / tot["G0"] <= 1.5
    gate1 = tests["I1"]["pass"] and ops_ok  # compute rule (PLAN 7) applied to both gates
    gate2 = tests["M1"]["pass"] and tests["M2"]["pass"] and ops_ok
    out.update({"tests": tests, "solve_rate": rate, "total_ops": tot, "ops_ratio_G1_G0": tot["G1"] / tot["G0"],
                "cap_rate": cap,
                "verdict": {"gate1_intelligence": gate1, "gate2_improver": gate2,
                            "gate3_dual": gate1 and gate2,
                            "label": "dual" if gate1 and gate2 else "single-axis (intelligence)" if gate1
                            else "single-axis (improver)" if gate2 else "no improvement shown",
                            "compounding_G2_over_G1": all(tests[k]["meets_thresholds"] for k in ("I3", "M3", "M4"))}})
    if len(sys.argv) > 3:
        imp = rows(sys.argv[3])
        cs, ct = cfg["curriculum_seeds"], cfg["curriculum_tasks"]
        gi, di, mi = grid(imp, ["G0", "G1", "G2"], cs, ct)
        sec = {"n_duplicates": di, "n_missing": len(mi), "label": "secondary, in-distribution (P1 learned from these functions)"}
        if not di and not mi:
            for name, a, b in (("M2cur_G1_G0", "G1", "G0"), ("M2cur_G2_G1", "G2", "G1")):
                logs = []
                for s in cs:
                    def rate(arm):
                        inv = sum(solved(gi[(arm, s, t)]) for t in ct)
                        return (inv + c) / (sum(int(gi[(arm, s, t)]["ops"]) for t in ct) / 1e5)
                    logs.append(math.log(rate(a)) - math.log(rate(b)))
                bt = sorted(boot_seeds(logs, R, bs))
                sec[name] = {"ratio": math.exp(sum(logs) / len(logs)), "lower95_log": pct(bt, alpha),
                             "p": (sum(1 for x in bt if x <= 0) + 1) / (R + 1)}
        out["improver_curriculum_secondary_in_distribution"] = sec
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

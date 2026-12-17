#!/usr/bin/env python3
"""SELFMOD-1 independent scorer. Standard library only; imports no CAIN code.

usage: scorer.py results.jsonl arms_meta.json seeds.txt [B_SEARCH] [--json OUT]

Reads the per-cell rows (arm, seed, task, solved, status, ops, ...) and the arm
meta (self-mod records, meta ops), recomputes every number, and prints:
  - per-arm solve rate, cap rate, total ops;
  - OUTCOME A (downstream capability): bootstrap contrasts of SELF_MOD vs every control;
  - OUTCOME B (improvement-machinery): generational dev invention curve from meta records.

All numbers are rebuilt from raw rows, never from any runner summary.
"""
import sys, json, math, random, statistics as st

ARMS = ["FROZEN", "SELF_MOD", "RANDOM_EDIT", "EXTRA_SEARCH", "MEMORY_ONLY", "HAND", "BEST_STATIC", "SHUFFLED"]
NB, BSEED, ALPHA = 10000, 20261217, 0.05


def main():
    results_path = sys.argv[1]
    meta_path = sys.argv[2]
    seeds_path = sys.argv[3]
    B = int(sys.argv[4]) if len(sys.argv) > 4 else 60000
    jout = None
    if "--json" in sys.argv:
        jout = sys.argv[sys.argv.index("--json") + 1]

    held = [json.loads(l) for l in open(results_path) if l.strip()]
    meta = json.load(open(meta_path)) if meta_path else {}
    seeds = [int(x) for x in open(seeds_path).read().split()]

    cell = {}
    for r in held:
        k = (r["arm"], r["seed"], r["task"])
        if k in cell:
            sys.exit(f"duplicate cell {k}")
        cell[k] = r
    tasks = sorted({r["task"] for r in held})
    n = len(tasks)

    def solved(a, s, t): return 1.0 if cell[(a, s, t)]["solved"] else 0.0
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

    def lower(v): return v[int(ALPHA * NB)]
    def upper(v): return v[int((1 - ALPHA) * NB) - 1]
    def p_le0(v): return (sum(1 for x in v if x <= 0) + 1) / (NB + 1)

    res = {"n_seeds": len(seeds), "n_tasks": n, "tasks": tasks, "budget": B}

    per_arm = {}
    for a in ARMS:
        per_arm[a] = dict(
            solve=round(st.mean(solved(a, s, t) for s in seeds for t in tasks), 4),
            cap_rate=round(st.mean(1.0 if cell[(a, s, t)]["status"] == "budget" else 0.0
                                   for s in seeds for t in tasks), 4),
            total_ops=sum(cell[(a, s, t)]["ops"] for s in seeds for t in tasks),
        )
    res["per_arm"] = per_arm

    # OUTCOME A: SELF_MOD vs each control (two-way bootstrap)
    contrasts = {}
    for ctl in ["FROZEN", "EXTRA_SEARCH", "RANDOM_EDIT", "MEMORY_ONLY", "SHUFFLED", "HAND", "BEST_STATIC"]:
        f = lambda s, t, ctl=ctl: solved("SELF_MOD", s, t) - solved(ctl, s, t)
        e, v = boot2(f)
        contrasts[f"SELF_MOD-{ctl}"] = dict(estimate=round(e, 4), lower95=round(lower(v), 4),
                                            p=p_le0(v))
    res["outcome_A_contrasts"] = contrasts

    # OUTCOME B: generational dev invention curve (from self-mod records)
    outB = None
    sm_meta = meta.get("arms", {}).get("SELF_MOD", {}).get("meta", {})
    if sm_meta.get("records"):
        recs = sm_meta["records"]
        outB = {"generations": [{"g": i, "parent_test_solved": r["parent_test_solved"],
                                 "child_test_solved": r["child_test_solved"],
                                 "accepted": r["accepted"], "selfmod_ops": r["selfmod_ops"]}
                                for i, r in enumerate(recs)],
                "meta_ops": meta.get("arms", {}).get("SELF_MOD", {}).get("meta_ops")}
    res["outcome_B_machinery"] = outB

    print(json.dumps(res, indent=1))
    if jout:
        json.dump(res, open(jout, "w"), indent=1)


if __name__ == "__main__":
    main()

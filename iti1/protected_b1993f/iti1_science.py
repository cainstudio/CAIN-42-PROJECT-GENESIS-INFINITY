#!/usr/bin/env python3
"""ITI-1 third-path science check (updated to PLAN v2 section 6): recompute H1-H4 and the level verdicts from raw rows (session b1993f).

DRAFT written from ITI-1 PLAN.md (draft of 17 Dec) section 6, before PLAN FINAL. Standard library only.
It reads no ITI-1 runner code. Every constant below is checked against PLAN FINAL before freeze; the
open interpretation choices are listed in OPEN_QUESTIONS and must be settled in the frozen plan.

Input rows (JSONL), one per (arm, lineage, eval seed, task):
  {"arm", "lineage", "seed", "task", "solved": bool, "ops": int, "budget": int}
Optional protected verdict file from iti1_protected.py: cells with protected == "FAIL" are set to 0.

Usage: iti1_science.py RAW.jsonl [--protected RES.json] [--out OUT.json]
"""
import argparse, collections, json, random, sys

sys.dont_write_bytecode = True

# PLAN section 6 (draft); re-checked against PLAN FINAL.
SESOI = 0.04
ALPHA = 0.05
N_BOOT = 10000
BOOT_SEED = 20261218
E_FINAL = "E_FULL_G4"
H1 = (E_FINAL, "A_FROZEN")
H2 = [(E_FINAL, b) for b in ("G_EXTRA_SEARCH", "C_RANDOM_MOD", "ABL_SHUFFLED_MOD", "B_PRIOR_ONLY")]
H3 = ("SWAP_M_E_final", "SWAP_M0")
H4 = [("E_FULL_G%d" % (g + 1), "E_FULL_G%d" % g) for g in range(4)]

OPEN_QUESTIONS_ANSWERED_BY_PLAN_V2 = "Q1-Q8, Q10 answered by PLAN v2 section 6 (b5544a, 18 Dec)"
OPEN_QUESTIONS = [
    "(answered) Q1 Arm names in raw rows: are E's generations 'E_FULL_G0'..'E_FULL_G4' and is E_G0 identical to A_FROZEN (same S0, M0)?",
    "(answered) Q2 H2 under Holm: treated here as ONE family member whose p is the max of its four one-sided p-values (intersection-union). Confirm.",
    "(answered) Q3 'lower bound' = the one-sided (1 - alpha_Holm) bootstrap percentile of the difference, i.e. Holm-adjusted, not a fixed 5th percentile. Confirm.",
    "(answered) Q4 Bootstrap p-value = share of resampled differences <= 0. Confirm.",
    "(answered) Q5 Two-way bootstrap = resample lineages and tasks independently with replacement and average the difference over the resampled grid (pairs kept by (lineage, task)). Confirm.",
    "(answered) Q6 H4 'each > 0 with lower bound > 0', and the text says 'Sustained only if all three pass' while listing FOUR transitions. Which: 3 or 4?",
    "(answered) Q7 Are H4 transitions in the Holm family? Draft: no (Level 3 is separate); each at one-sided alpha 0.05 unadjusted. Confirm.",
    "(answered) Q8 Does H3 also need >= SESOI (it says >= 0.04 and lower bound > 0)? Draft: yes.",
    "Q9 (agreed, in PLAN v2 section 5) Protected UNCHECKED cells (unsupported domain) keep their raw value; FAIL cells set to 0. Confirm (agreed with owner).",
    "(answered) Q10 Level 2 needs 'an accepted edit in every lineage's final S that changes candidate generation'. Which raw field carries that? Not computable from solve rows alone.",
]


def load(raw, protected):
    fails = set()
    if protected:
        for c in json.load(open(protected))["cells"]:
            if c["protected"] == "FAIL":
                fails.add((c["arm"], str(c["lineage"]), str(c["seed"]), c["task"]))
    cell = {}; over = collections.Counter(); zeroed = collections.Counter(); dup = 0
    for l in open(raw):
        if not l.strip():
            continue
        r = json.loads(l); k = (r["arm"], str(r["lineage"]), str(r["seed"]), r["task"])
        if k in cell:
            dup += 1; continue
        v = 1.0 if r["solved"] else 0.0
        if v and r["ops"] > r["budget"]:
            v = 0.0; over[r["arm"]] += 1          # budget rule
        if v and k in fails:
            v = 0.0; zeroed[r["arm"]] += 1        # protected rule
        cell[k] = v
    # unit: mean solve per (arm, lineage, task) over eval seeds
    acc = collections.defaultdict(list)
    for (a, L, s, t), v in cell.items():
        acc[(a, L, t)].append(v)
    unit = {k: sum(v) / len(v) for k, v in acc.items()}
    return unit, over, zeroed, dup


def grid(unit, arm):
    return {(L, t): v for (a, L, t), v in unit.items() if a == arm}


def contrast_matrix(unit, a, b):
    ga, gb = grid(unit, a), grid(unit, b)
    if not ga or set(ga) != set(gb):
        return None
    Ls = sorted({k[0] for k in ga}, key=lambda x: (len(x), x)); Ts = sorted({k[1] for k in ga})
    if len(ga) != len(Ls) * len(Ts):
        return None
    return [[ga[(L, t)] - gb[(L, t)] for t in Ts] for L in Ls]


def boot(D, rng):
    """PLAN v2 section 6: per resample, L lineage indices then T task indices, both rng.integers."""
    import numpy as np
    D = np.asarray(D, dtype=float); L, T = D.shape
    dist = np.empty(N_BOOT)
    for i in range(N_BOOT):
        li = rng.integers(0, L, size=L); ti = rng.integers(0, T, size=T)
        dist[i] = D[np.ix_(li, ti)].mean()
    return {"diff": float(D.mean()), "p": float((dist <= 0).mean()), "lower5": float(np.percentile(dist, 5)),
            "n_lineages": L, "n_tasks": T}


def holm(ps):
    order = sorted(ps, key=ps.get); m = len(order); adj = {}; run = 0.0
    for i, h in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[h])); adj[h] = run
    return adj


def main():
    import numpy as np
    ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("--protected"); ap.add_argument("--out")
    ap.add_argument("--arms-meta", help="results/arms_meta.json (key e_final_changes_generation: {lineage str: bool})")
    a = ap.parse_args()
    unit, over, zeroed, dup = load(a.raw, a.protected)
    rng = np.random.default_rng(BOOT_SEED)
    res = {"open_questions": OPEN_QUESTIONS, "duplicates_ignored": dup,
           "budget_rule_zeroed": dict(over), "protected_zeroed": dict(zeroed), "contrasts": {}}
    order = [("H1", H1)] + [("H2" + "abcd"[i], p) for i, p in enumerate(H2)] + [("H3", H3)] + \
            [("H4" + "abcd"[i], p) for i, p in enumerate(H4)]
    c = {}
    for name, pair in order:  # same generator, fixed order (PLAN v2)
        D = contrast_matrix(unit, *pair)
        c[name] = None if D is None else boot(D, rng)
        res["contrasts"][name] = c[name] and dict(c[name], arms=list(pair))
    ok_all = all(c[k] for k in c)
    if not ok_all:
        res["verdict"] = {"level1": "NOT SCORABLE (incomplete grid)", "missing": [k for k in c if not c[k]]}
    else:
        h2 = [c["H2" + x] for x in "abcd"]
        ps = {"H1": c["H1"]["p"], "H2": max(x["p"] for x in h2), "H3": c["H3"]["p"]}
        adj = holm(ps)
        ok = {"H1": c["H1"]["diff"] >= SESOI and adj["H1"] <= ALPHA,
              "H2": all(x["diff"] > 0 and x["p"] <= ALPHA for x in h2) and adj["H2"] <= ALPHA,
              "H3": c["H3"]["diff"] >= SESOI and adj["H3"] <= ALPHA,
              "H4": all(c["H4" + x]["diff"] > 0 and c["H4" + x]["p"] <= ALPHA for x in "abcd")}
        lvl1 = ok["H1"] and ok["H2"] and ok["H3"]
        flags = json.load(open(a.arms_meta))["e_final_changes_generation"] if a.arms_meta else None
        if flags is not None:
            lins = {k[1] for k in unit}
            if set(map(str, flags)) != lins:
                flags = {}  # a lineage missing from the flags: Level 2 not met
        lvl2 = lvl1 and flags is not None and len(flags) > 0 and all(flags.values())
        res["holm_adjusted_p"] = adj; res["pass"] = ok
        res["verdict"] = {"level1": "MET" if lvl1 else "NOT MET",
                          "level2": "MET" if lvl2 else ("NOT MET" if not lvl1 or flags is not None else "NEEDS EDIT FLAGS"),
                          "level3": "MET" if lvl1 and ok["H4"] else "NOT MET"}
    g0 = grid(unit, "E_FULL_G0"); af = grid(unit, "A_FROZEN")
    res["determinism_E_G0_equals_A_FROZEN"] = (g0 == af) if g0 and af else None
    out = json.dumps(res, indent=1, sort_keys=True)
    if a.out:
        open(a.out, "w").write(out + "\n")
    print(json.dumps({"pass": res.get("pass"), "verdict": res["verdict"]}, sort_keys=True))


if __name__ == "__main__":
    main()

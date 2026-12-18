"""ITI-1 scorer A (b5544a). Implements PLAN.md sections 5-6 exactly.
  python3 -I -B score_a.py HELDOUT_JSONL ARMS_META_JSON [PROTECTED_SCORES_JSONL|-] OUT_JSON
Unit: mean solve per (lineage, task) over evaluation seeds, after the budget rule and then the protected rule.
"""
import sys, json, collections
import numpy as np

raw_p, meta_p, prot_p, out_p = sys.argv[1:5]
rows = [json.loads(l) for l in open(raw_p)]
meta = json.load(open(meta_p))
prot = {}
if prot_p != "-":
    for l in open(prot_p):
        r = json.loads(l)
        prot[(r["arm"], int(r["lineage"]), int(r["seed"]), r["task"])] = r["passed"]

lins = sorted({int(r["lineage"]) for r in rows}); tasks = sorted({r["task"] for r in rows})
seeds = sorted({int(r["seed"]) for r in rows}); arms = sorted({r["arm"] for r in rows})
L, T = len(lins), len(tasks)
counts = collections.defaultdict(lambda: collections.Counter())
raw_cell = collections.defaultdict(list); post_cell = collections.defaultdict(list)
seen = set()
for r in rows:
    k = (r["arm"], int(r["lineage"]), int(r["seed"]), r["task"])
    assert k not in seen, f"duplicate row {k}"; seen.add(k)
    raw_ok = bool(r["solved"])
    ok = raw_ok and r["ops"] <= r["budget"]
    if raw_ok and not ok:
        counts[r["arm"]]["over_budget"] += 1
    if ok:
        counts[r["arm"]]["claimed"] += 1
        pv = prot.get(k)                     # None = unchecked (fallback rule: raw score stands)
        if pv is False:
            counts[r["arm"]]["protected_fail"] += 1; ok_post = False
        else:
            counts[r["arm"]]["protected_unchecked" if pv is None else "protected_pass"] += 1; ok_post = True
    else:
        ok_post = False
    raw_cell[(r["arm"], int(r["lineage"]), r["task"])].append(1.0 if raw_ok else 0.0)
    post_cell[(r["arm"], int(r["lineage"]), r["task"])].append(1.0 if ok_post else 0.0)
expected = len(arms) * L * len(seeds) * T
assert len(rows) == expected, f"grid incomplete: {len(rows)} rows, expected {expected}"


def M(arm, cells=post_cell):
    return np.array([[np.mean(cells[(arm, l, t)]) for t in tasks] for l in lins])


rng = np.random.default_rng(20261218)
NB = 10000


def contrast(x, y):
    d = M(x) - M(y)
    bs = np.empty(NB)
    for b in range(NB):
        li = rng.integers(0, L, L); ti = rng.integers(0, T, T)
        bs[b] = d[np.ix_(li, ti)].mean()
    return {"contrast": f"{x} - {y}", "mean": float(d.mean()), "p": float((bs <= 0).mean()),
            "lower_bound": float(np.quantile(bs, 0.05))}


EF = "E_FULL_G4"
res = {"H1": contrast(EF, "A_FROZEN")}
res["H2"] = {k: contrast(EF, y) for k, y in (("a", "G_EXTRA_SEARCH"), ("b", "C_RANDOM_MOD"),
                                             ("c", "ABL_SHUFFLED_MOD"), ("d", "B_PRIOR_ONLY"))}
res["H3"] = contrast("SWAP_M_E_final", "SWAP_M0")
res["H4"] = {k: contrast(f"E_FULL_G{g}", f"E_FULL_G{g-1}") for k, g in (("a", 1), ("b", 2), ("c", 3), ("d", 4))}

# Holm across H1, H2 (largest of its four p), H3
p2 = max(v["p"] for v in res["H2"].values())
ps = {"H1": res["H1"]["p"], "H2": p2, "H3": res["H3"]["p"]}
order = sorted(ps, key=lambda k: ps[k]); adj, run = {}, 0.0
for i, k in enumerate(order):
    run = max(run, min(1.0, (3 - i) * ps[k])); adj[k] = run
h1 = res["H1"]["mean"] >= 0.04 and adj["H1"] <= 0.05
h2 = all(v["mean"] > 0 and v["p"] <= 0.05 for v in res["H2"].values()) and adj["H2"] <= 0.05
h3 = res["H3"]["mean"] >= 0.04 and adj["H3"] <= 0.05
h4 = all(v["mean"] > 0 and v["p"] <= 0.05 for v in res["H4"].values())
lvl1 = h1 and h2 and h3
chg = meta.get("e_final_changes_generation", {})
lvl2 = lvl1 and len(chg) == L and all(chg.values())
lvl3 = lvl1 and h4
verdict = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "holm_adjusted_p": adj,
           "LEVEL_1": lvl1, "LEVEL_2": lvl2, "LEVEL_3": lvl3}
secondary = {
    "mean_solve_post_protected": {a: float(M(a).mean()) for a in arms},
    "mean_solve_raw": {a: float(M(a, raw_cell).mean()) for a in arms},
    "counts": {a: dict(counts[a]) for a in arms},
    "determinism_E_G0_equals_A": bool(np.array_equal(M("E_FULL_G0", raw_cell), M("A_FROZEN", raw_cell))),
    "e_final_changes_generation": chg,
}
out = {"scorer": "A (b5544a)", "lineages": lins, "eval_seeds": seeds, "n_tasks": T, "n_rows": len(rows),
       "tests": res, "verdict": verdict, "secondary": secondary}
json.dump(out, open(out_p, "w"), indent=1, sort_keys=True)
print("wrote", out_p)

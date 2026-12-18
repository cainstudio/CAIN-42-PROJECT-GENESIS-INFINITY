"""ITI-1 scorer A (b5544a; updated to plan v4 by da6199 before freeze). Implements PLAN.md sections 5-6.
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
        k = (r["arm"], int(r["lineage"]), int(r["seed"]), r["task"])
        assert k not in prot, f"duplicate protected row {k}"
        assert r["verdict"] in ("PASS", "FAIL", "UNCHECKED"), f"bad verdict {r['verdict']}"
        prot[k] = (r["verdict"], r["program_sha256"])
ARMS = ["A_FROZEN"] + [f"E_FULL_G{g}" for g in range(5)] + ["D_SELF_S_G1", "D_SELF_S_G4", "ABL_NO_HISTORY_G4",
        "ABL_K1_G4", "C_RANDOM_MOD", "ABL_SHUFFLED_MOD", "B_PRIOR_ONLY", "F_HAND", "G_EXTRA_SEARCH",
        "SWAP_M0", "SWAP_M_E_G1", "SWAP_M_E_final", "ONE_SHOT_POOLED"]
assert len(ARMS) == 19

lins = sorted({int(r["lineage"]) for r in rows}); tasks = sorted({r["task"] for r in rows})   # ints ascending; task ids in string order
seeds = sorted({int(r["seed"]) for r in rows}); arms = sorted({r["arm"] for r in rows})
L, T = len(lins), len(tasks)
counts = collections.defaultdict(lambda: collections.Counter())
raw_cell = collections.defaultdict(list); post_cell = collections.defaultdict(list); strict_cell = collections.defaultdict(list)
seen = set()
for r in rows:
    k = (r["arm"], int(r["lineage"]), int(r["seed"]), r["task"])
    assert k not in seen, f"duplicate row {k}"; seen.add(k)
    raw_ok = bool(r["solved"])
    ok = raw_ok and r["ops"] <= r["budget"]
    if raw_ok and not ok:
        counts[r["arm"]]["over_budget"] += 1
    pv = None
    if ok:
        counts[r["arm"]]["claimed"] += 1
        if prot_p == "-":
            pv = "UNCHECKED"                  # no protected file given (testing only; the verdict run passes one)
        else:
            assert k in prot, f"solved row without a protected row {k}"
            pv, psha = prot[k]
            assert psha == r["program_sha256"], f"program_sha256 mismatch {k}"
        if pv == "FAIL":
            counts[r["arm"]]["protected_fail"] += 1; ok_post = False
        else:
            counts[r["arm"]]["protected_unchecked" if pv == "UNCHECKED" else "protected_pass"] += 1; ok_post = True
    else:
        ok_post = False
    raw_cell[(r["arm"], int(r["lineage"]), r["task"])].append(1.0 if raw_ok else 0.0)
    post_cell[(r["arm"], int(r["lineage"]), r["task"])].append(1.0 if ok_post else 0.0)
    strict_cell[(r["arm"], int(r["lineage"]), r["task"])].append(1.0 if (ok_post and pv == "PASS") else 0.0)
assert arms == sorted(ARMS), f"arm set differs from the plan: {arms}"
assert len(seeds) == 4 and T == 25, f"expected 4 seeds x 25 tasks, got {len(seeds)} x {T}"
expected = len(ARMS) * L * len(seeds) * T
assert len(rows) == expected, f"grid incomplete: {len(rows)} rows, expected {expected}"


def M(arm, cells=post_cell):
    return np.array([[np.mean(cells[(arm, l, t)]) for t in tasks] for l in lins])


# plan v4 section 6: the determinism check must hold before anything is scored
assert np.array_equal(M("E_FULL_G0", raw_cell), M("A_FROZEN", raw_cell)), \
    "DETERMINISM CHECK FAILED: E_FULL_G0 != A_FROZEN; scoring stops, the mismatch is published"


rng = np.random.default_rng(20261218)
NB = 10000


def contrast(x, y, cells=post_cell, rng=rng):
    d = M(x, cells) - M(y, cells)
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
h4 = all(v["mean"] >= 0.02 and v["p"] <= 0.05 for v in res["H4"].values())
eng = meta.get("engagement", {})
assert len(eng) == L, "arms_meta.json lacks engagement facts for every lineage"
n_noeng = sum(1 for v in eng.values() if v["s_edits_accepted"] == 0)
s_engaged = n_noeng * 2 < L                      # E accepted >= 1 S edit in more than half the lineages
m_engaged = any(v["m_changed"] for v in eng.values())
status = {"H1": "PASS" if h1 else "NOT MET", "H2": "PASS" if h2 else "NOT MET",
          "H3": "PASS" if h3 else "NOT MET", "H4": "PASS" if h4 else "NOT MET"}
if not s_engaged:
    h1 = h2 = h4 = False
    for k in ("H1", "H2", "H4"): status[k] = "NOT MET - mechanism did not engage"
if not m_engaged:
    h3 = False; status["H3"] = "NOT TESTED - M unchanged"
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
rng2 = np.random.default_rng(20261219)      # secondaries never touch the primary stream
sec_contrasts = {"E4_minus_ONE_SHOT_POOLED": contrast(EF, "ONE_SHOT_POOLED", rng=rng2),
                 "E4_minus_D_SELF_S_G4": contrast(EF, "D_SELF_S_G4", rng=rng2),
                 "E4_minus_F_HAND": contrast(EF, "F_HAND", rng=rng2)}
unchecked_as_zero = {"H1": contrast(EF, "A_FROZEN", strict_cell, rng2),
                     "H3": contrast("SWAP_M_E_final", "SWAP_M0", strict_cell, rng2),
                     "H2": {k: contrast(EF, y, strict_cell, rng2) for k, y in (("a", "G_EXTRA_SEARCH"), ("b", "C_RANDOM_MOD"),
                                                                       ("c", "ABL_SHUFFLED_MOD"), ("d", "B_PRIOR_ONLY"))}}


def pack(c, padj=None, ok=None):
    d = {"mean": c["mean"], "lo5": c["lower_bound"], "p_raw": c["p"]}
    if padj is not None: d["p_holm"] = padj
    if ok is not None: d["pass"] = ok
    return d


T_H4 = {k: dict(pack(v), **{"pass": v["mean"] >= 0.02 and v["p"] <= 0.05}) for k, v in res["H4"].items()}
out = {
    "H1": pack(res["H1"], adj["H1"], h1),
    "H2": dict({k: pack(v) for k, v in res["H2"].items()}, p_raw=p2, p_holm=adj["H2"], **{"pass": h2}),
    "H3": pack(res["H3"], adj["H3"], h3),
    "H4": dict(T_H4, **{"pass": h4}),
    "levels": {"1": lvl1, "2": lvl2, "3": lvl3},
    "status": status,
    "engagement": {"per_lineage": eng, "s_engaged": s_engaged, "m_engaged": m_engaged},
    "secondary_contrasts": sec_contrasts,
    "unchecked_as_zero": unchecked_as_zero,
    "numpy_version": np.__version__,
    "budget_violations": {a: counts[a]["over_budget"] for a in ARMS},
    "protected_fail": {a: counts[a]["protected_fail"] for a in ARMS},
    "protected_unchecked": {a: counts[a]["protected_unchecked"] for a in ARMS},
    "raw_vs_post": {a: {"raw": secondary["mean_solve_raw"][a], "post": secondary["mean_solve_post_protected"][a]} for a in ARMS},
    "scorer": "A", "lineages": lins, "eval_seeds": seeds, "n_tasks": T, "n_rows": len(rows),
    "secondary": secondary,
}
json.dump(out, open(out_p, "w"), indent=1, sort_keys=True)
print("wrote", out_p)

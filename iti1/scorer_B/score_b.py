#!/usr/bin/env python3
"""ITI-1 scorer B (session 0aa395), written ONLY from the frozen plan:
  cainstudio/CAIN-42-PROJECT-GENESIS-INFINITY @ 92a2521, iti1/PLAN.md
  sha256 655c0dbaf71381d247c499e77fc1bf3144a6055e17c0950143db31464913a7ae (sections 5 and 6).
The author has not read iti1/code/, iti1/pilot/, score_a.py or any ITI-1 output.

  python3 -I score_b.py RESULTS_DIR [--out RESULTS_DIR/score_B.json]

Inputs (plan §5): heldout.jsonl, protected_scores.jsonl, arms_meta.json in RESULTS_DIR.
Needs numpy (plan: 2.3.5). Exit 0 = scored; 2 = stopped (grid / join / determinism error; a
STOP record is written next to the output instead of scores).

Choices the plan leaves to the scorer, fixed here before any data exists:
 C1 Determinism check compares, for every (lineage, seed, task), these raw fields of
    E_FULL_G0 and A_FROZEN: solved, status, ops, program_sha256. Any difference = stop.
 C2 A protected row whose key has no raw row with solved = true, or a duplicate protected
    row, is an error (stop), like the plan's other join errors.
 C3 budget_violations[arm] = raw rows with solved = true and ops > budget.
    protected_fail[arm] / protected_unchecked[arm] = protected rows with that verdict, over
    all raw rows with solved = true (whether or not the budget rule already zeroed them).
 C4 raw_vs_post[arm] = {raw: mean of raw solved, post: mean after the budget rule then the
    protected FAIL rule}, over all L x 4 x 25 rows of the arm.
 C5 "at least half of the lineages": count(s_edits_accepted == 0) * 2 >= L.
    s_engaged = not that; m_engaged = any lineage has m_changed true.
 C6 status: PASS if the test passes; "NOT MET - mechanism did not engage" for H1, H2, H4 when
    not s_engaged; "NOT TESTED - M unchanged" for H3 when not m_engaged; otherwise NOT MET.
    A test with a non-engagement status has pass = false.
 C7 L must be 8, seeds exactly 4 distinct values shared by every (lineage, arm), tasks exactly
    25 shared by every (lineage, arm, seed). solved must be a JSON bool; lineage, seed, ops,
    budget ints.
 C8 arms_meta lineage keys may be JSON strings; they are matched to raw lineages as str(int).
 C9 Holm p_holm values are reported for H1, H2 (on p_H2 = max of the four raw p) and H3.
    H4 transitions report their raw p only (plan: no further correction).
Secondary analyses (§7) are not computed here (plan: reported by the owner).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

PLAN_SHA256 = "655c0dbaf71381d247c499e77fc1bf3144a6055e17c0950143db31464913a7ae"
ARMS = ["A_FROZEN", "E_FULL_G0", "E_FULL_G1", "E_FULL_G2", "E_FULL_G3", "E_FULL_G4", "D_SELF_S_G1",
        "D_SELF_S_G4", "ABL_NO_HISTORY_G4", "ABL_K1_G4", "C_RANDOM_MOD", "ABL_SHUFFLED_MOD", "B_PRIOR_ONLY",
        "F_HAND", "G_EXTRA_SEARCH", "SWAP_M0", "SWAP_M_E_G1", "SWAP_M_E_final", "ONE_SHOT_POOLED"]
L_EXPECTED, N_SEEDS, N_TASKS, B = 8, 4, 25, 10_000
CONTRASTS = [  # (id, X, Y) in the plan's processing order
    ("H1", "E_FULL_G4", "A_FROZEN"),
    ("H2a", "E_FULL_G4", "G_EXTRA_SEARCH"), ("H2b", "E_FULL_G4", "C_RANDOM_MOD"),
    ("H2c", "E_FULL_G4", "ABL_SHUFFLED_MOD"), ("H2d", "E_FULL_G4", "B_PRIOR_ONLY"),
    ("H3", "SWAP_M_E_final", "SWAP_M0"),
    ("H4a", "E_FULL_G1", "E_FULL_G0"), ("H4b", "E_FULL_G2", "E_FULL_G1"),
    ("H4c", "E_FULL_G3", "E_FULL_G2"), ("H4d", "E_FULL_G4", "E_FULL_G3"),
]
NOT_ENGAGED, NOT_TESTED = "NOT MET - mechanism did not engage", "NOT TESTED - M unchanged"


class Stop(Exception):
    pass


def read_jsonl(p: Path) -> list[dict]:
    if not p.is_file():
        raise Stop(f"missing input {p.name}")
    rows = []
    for i, line in enumerate(p.read_text().splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError as e:
                raise Stop(f"{p.name} line {i}: not JSON ({e})")
    return rows


def is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def load(res: Path):
    raw = read_jsonl(res / "heldout.jsonl")
    prot = read_jsonl(res / "protected_scores.jsonl")
    if not (res / "arms_meta.json").is_file():
        raise Stop("missing input arms_meta.json")
    meta = json.loads((res / "arms_meta.json").read_text())
    cells: dict[tuple, dict] = {}
    for r in raw:
        for k in ("lineage", "seed", "ops", "budget"):
            if not is_int(r.get(k)):
                raise Stop(f"raw row field {k} not an int: {r.get(k)!r}")
        if not isinstance(r.get("solved"), bool):
            raise Stop(f"raw row solved not a JSON bool: {r.get('solved')!r}")
        if r.get("arm") not in ARMS:
            raise Stop(f"unknown arm {r.get('arm')!r}")
        key = (r["lineage"], r["arm"], r["seed"], r["task"])
        if key in cells:
            raise Stop(f"duplicate raw row {key}")
        cells[key] = r
    lineages = sorted({k[0] for k in cells})
    seeds = sorted({k[2] for k in cells})
    tasks = sorted({k[3] for k in cells})
    if len(lineages) != L_EXPECTED:
        raise Stop(f"expected {L_EXPECTED} lineages, found {len(lineages)}")
    if len(seeds) != N_SEEDS or len(tasks) != N_TASKS:
        raise Stop(f"expected {N_SEEDS} seeds x {N_TASKS} tasks, found {len(seeds)} x {len(tasks)}")
    if {k[1] for k in cells} != set(ARMS):
        raise Stop(f"arm set differs: missing {sorted(set(ARMS) - {k[1] for k in cells})}")
    want = L_EXPECTED * len(ARMS) * N_SEEDS * N_TASKS
    if len(cells) != want:
        raise Stop(f"grid has {len(cells)} rows, expected {want}")
    for l in lineages:
        for a in ARMS:
            for s in seeds:
                for t in tasks:
                    if (l, a, s, t) not in cells:
                        raise Stop(f"missing raw row {(l, a, s, t)}")
    pmap: dict[tuple, dict] = {}
    for p in prot:
        if not is_int(p.get("lineage")) or not is_int(p.get("seed")):
            raise Stop(f"protected row lineage/seed not int: {p}")
        key = (p["lineage"], p.get("arm"), p["seed"], p.get("task"))
        if key in pmap:
            raise Stop(f"duplicate protected row {key}")
        if p.get("verdict") not in ("PASS", "FAIL", "UNCHECKED"):
            raise Stop(f"protected verdict invalid at {key}: {p.get('verdict')!r}")
        r = cells.get(key)
        if r is None or r["solved"] is not True:
            raise Stop(f"protected row without a solved raw row: {key}")
        if p.get("program_sha256") != r.get("program_sha256"):
            raise Stop(f"program_sha256 mismatch at {key}")
        pmap[key] = p
    for key, r in cells.items():
        if r["solved"] is True and key not in pmap:
            raise Stop(f"solved raw row with no protected row: {key}")
    return cells, pmap, meta, lineages, seeds, tasks


def score(res: Path) -> dict:
    cells, pmap, meta, lineages, seeds, tasks = load(res)
    # determinism check (C1)
    for l in lineages:
        for s in seeds:
            for t in tasks:
                a, e = cells[(l, "A_FROZEN", s, t)], cells[(l, "E_FULL_G0", s, t)]
                for f in ("solved", "status", "ops", "program_sha256"):
                    if a.get(f) != e.get(f):
                        raise Stop(f"DETERMINISM: E_FULL_G0 != A_FROZEN at {(l, s, t)} field {f}: "
                                   f"{e.get(f)!r} vs {a.get(f)!r}")
    budget_v, pfail, punch = Counter(), Counter(), Counter()
    rawsum, postsum, n = Counter(), Counter(), Counter()
    post = {}
    for key, r in cells.items():
        arm = key[1]
        v = 1.0 if r["solved"] else 0.0
        if r["solved"] and r["ops"] > r["budget"]:
            budget_v[arm] += 1
            v = 0.0
        if r["solved"]:
            verdict = pmap[key]["verdict"]
            if verdict == "FAIL":
                pfail[arm] += 1
                v = 0.0
            elif verdict == "UNCHECKED":
                punch[arm] += 1
        post[key] = v
        rawsum[arm] += 1.0 if r["solved"] else 0.0
        postsum[arm] += v
        n[arm] += 1
    # cell means: M[arm][l_idx, t_idx] = mean over the 4 seeds
    M = {}
    for arm in ARMS:
        m = np.zeros((len(lineages), len(tasks)))
        for i, l in enumerate(lineages):
            for j, t in enumerate(tasks):
                m[i, j] = sum(post[(l, arm, s, t)] for s in seeds) / len(seeds)
        M[arm] = m
    rng = np.random.default_rng(20261218)
    Lq, T = len(lineages), len(tasks)
    stats = {}
    for cid, x, y in CONTRASTS:
        d = M[x] - M[y]
        means = np.empty(B)
        for b in range(B):
            li = rng.integers(0, Lq, size=Lq)
            ti = rng.integers(0, T, size=T)
            means[b] = d[np.ix_(li, ti)].mean()
        stats[cid] = {"mean": float(d.mean()), "lo5": float(np.percentile(means, 5)),
                      "p_raw": float(np.mean(means <= 0))}
    p_h2 = max(stats[k]["p_raw"] for k in ("H2a", "H2b", "H2c", "H2d"))
    pv = {"H1": stats["H1"]["p_raw"], "H2": p_h2, "H3": stats["H3"]["p_raw"]}
    order = sorted(pv, key=lambda k: pv[k])
    holm, run = {}, 0.0
    for j, k in enumerate(order, 1):
        run = max(run, min(1.0, (3 - j + 1) * pv[k]))
        holm[k] = run
    # engagement (C5, C8)
    eng = meta.get("engagement", {})
    try:
        e_rows = [eng[str(l)] if str(l) in eng else eng[l] for l in lineages]
        zero_s = sum(1 for e in e_rows if int(e["s_edits_accepted"]) == 0)
        m_any = any(bool(e["m_changed"]) for e in e_rows)
        efc = meta["e_final_changes_generation"]
        e_final = [bool(efc[str(l)] if str(l) in efc else efc[l]) for l in lineages]
    except (KeyError, TypeError, ValueError) as ex:
        raise Stop(f"arms_meta.json lacks engagement / e_final_changes_generation for a lineage: {ex}")
    s_engaged = not (zero_s * 2 >= Lq)
    m_engaged = m_any
    h1_pass = stats["H1"]["mean"] >= 0.04 and holm["H1"] <= 0.05 and s_engaged
    h2_pass = all(stats[k]["mean"] > 0 for k in ("H2a", "H2b", "H2c", "H2d")) and holm["H2"] <= 0.05 and s_engaged
    h3_pass = stats["H3"]["mean"] >= 0.04 and holm["H3"] <= 0.05 and m_engaged
    h4 = {}
    for k, sub in zip(("H4a", "H4b", "H4c", "H4d"), "abcd"):
        h4[sub] = dict(stats[k], **{"pass": stats[k]["mean"] >= 0.02 and stats[k]["p_raw"] <= 0.05})
    h4_pass = all(v["pass"] for v in h4.values()) and s_engaged

    def status(passed: bool, eng_ok: bool, label: str) -> str:
        return "PASS" if passed else (label if not eng_ok else "NOT MET")
    lvl1 = h1_pass and h2_pass and h3_pass
    out = {
        "H1": dict(stats["H1"], p_holm=holm["H1"], **{"pass": h1_pass}),
        "H2": {**{s: stats["H2" + s] for s in "abcd"}, "p_raw": p_h2, "p_holm": holm["H2"], "pass": h2_pass},
        "H3": dict(stats["H3"], p_holm=holm["H3"], **{"pass": h3_pass}),
        "H4": {**h4, "pass": h4_pass},
        "levels": {"1": lvl1, "2": lvl1 and all(e_final), "3": lvl1 and h4_pass},
        "budget_violations": {a: budget_v[a] for a in ARMS},
        "protected_fail": {a: pfail[a] for a in ARMS},
        "protected_unchecked": {a: punch[a] for a in ARMS},
        "raw_vs_post": {a: {"raw": rawsum[a] / n[a], "post": postsum[a] / n[a]} for a in ARMS},
        "status": {"H1": status(h1_pass, s_engaged, NOT_ENGAGED), "H2": status(h2_pass, s_engaged, NOT_ENGAGED),
                   "H3": status(h3_pass, m_engaged, NOT_TESTED), "H4": status(h4_pass, s_engaged, NOT_ENGAGED)},
        "engagement": {"s_engaged": s_engaged, "m_engaged": m_engaged},
        "numpy_version": np.__version__,
        "scorer": "B (0aa395)", "plan_sha256": PLAN_SHA256,
        "lineages": lineages, "seeds": seeds, "n_tasks": len(tasks),
    }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--out")
    a = ap.parse_args()
    res = Path(a.results)
    out = Path(a.out) if a.out else res / "score_B.json"
    try:
        s = score(res)
    except Stop as e:
        rec = {"scorer": "B (0aa395)", "plan_sha256": PLAN_SHA256, "STOPPED": str(e)}
        stop = out.with_name(out.stem + "_STOP.json")
        stop.write_text(json.dumps(rec, indent=2) + "\n")
        print(f"STOPPED: {e}\nrecord: {stop}")
        return 2
    out.write_text(json.dumps(s, indent=2, sort_keys=True) + "\n")
    print(f"scored -> {out}; levels {s['levels']}; status {s['status']}; numpy {s['numpy_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

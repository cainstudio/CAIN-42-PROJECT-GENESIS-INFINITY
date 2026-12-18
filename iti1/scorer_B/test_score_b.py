#!/usr/bin/env python3
"""Synthetic self-test for score_b.py (no ITI-1 data). python3 -I test_score_b.py"""
import copy, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_b as S

LIN = [101, 202, 303, 404, 505, 606, 707, 808]; SEEDS = [11, 22, 33, 44]; TASKS = [f"t{i:02d}" for i in range(25)]
def cutoff(arm):
    return {"E_FULL_G1": 10, "E_FULL_G2": 15, "E_FULL_G3": 20, "E_FULL_G4": 25, "SWAP_M_E_final": 15}.get(arm, 5)
def make(effect=True):
    raw = []
    for l in LIN:
        for a in S.ARMS:
            for s in SEEDS:
                for i, t in enumerate(TASKS):
                    sol = i < (cutoff(a) if effect else 5)
                    prog = hashlib.sha256(f"{t}".encode()).hexdigest() if sol else None
                    raw.append({"lineage": l, "arm": a, "seed": s, "task": t, "solved": sol, "status": "ok" if sol else "fail",
                                "ops": 100, "budget": 30000, "phase": "x", "strategy": "x", "cpu_s": 0.1,
                                "program_sha256": prog, "program": "p" if sol else None})
    prot = [{"lineage": r["lineage"], "arm": r["arm"], "seed": r["seed"], "task": r["task"],
             "program_sha256": r["program_sha256"], "verdict": "PASS"} for r in raw if r["solved"]]
    meta = {"meta_ops": {}, "e_final_changes_generation": {str(l): True for l in LIN},
            "engagement": {str(l): {"s_edits_accepted": 3, "m_changed": True} for l in LIN}}
    return raw, prot, meta
def run(raw, prot, meta):
    d = Path(tempfile.mkdtemp(prefix="scoreb-"))
    (d / "heldout.jsonl").write_text("".join(json.dumps(r) + "\n" for r in raw))
    (d / "protected_scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in prot))
    (d / "arms_meta.json").write_text(json.dumps(meta))
    p = subprocess.run([sys.executable, "-I", str(HERE / "score_b.py"), str(d)], capture_output=True, text=True)
    out = json.loads((d / "score_B.json").read_text()) if p.returncode == 0 else json.loads((d / "score_B_STOP.json").read_text())
    return p.returncode, out
res = []
def chk(name, ok): res.append(ok); print(("ok  " if ok else "BAD ") + name)
raw, prot, meta = make(True)
rc, o = run(raw, prot, meta)
chk("effect: all levels 1-3 pass", rc == 0 and o["levels"] == {"1": True, "2": True, "3": True} and o["status"]["H1"] == "PASS")
chk("effect: H1 mean = 0.8, p 0", abs(o["H1"]["mean"] - 0.8) < 1e-12 and o["H1"]["p_raw"] == 0.0)
chk("effect: H4 transitions 0.2 each", all(abs(o["H4"][k]["mean"] - 0.2) < 1e-12 for k in "abcd"))
chk("effect: schema keys", set(o) >= {"H1","H2","H3","H4","levels","budget_violations","protected_fail","protected_unchecked","raw_vs_post","status","engagement","numpy_version"} and set(o["H2"]) >= {"a","b","c","d","p_raw","p_holm","pass"})
rc, o = run(*make(False))
chk("null: nothing passes, status NOT MET, p = 1", rc == 0 and not any(o["levels"].values()) and o["status"]["H1"] == "NOT MET" and o["H1"]["p_raw"] == 1.0)
m = copy.deepcopy(meta)
for l in LIN[:4]: m["engagement"][str(l)]["s_edits_accepted"] = 0
rc, o = run(raw, prot, m)
chk("engagement: 4 of 8 with 0 S edits -> H1/H2/H4 not engaged, H3 still PASS",
    rc == 0 and o["status"]["H1"] == o["status"]["H2"] == o["status"]["H4"] == S.NOT_ENGAGED and o["status"]["H3"] == "PASS" and not o["levels"]["1"])
m = copy.deepcopy(meta)
for l in LIN[:3]: m["engagement"][str(l)]["s_edits_accepted"] = 0
rc, o = run(raw, prot, m); chk("engagement: 3 of 8 zero -> still engaged", rc == 0 and o["engagement"]["s_engaged"] and o["levels"]["1"])
m = copy.deepcopy(meta)
for l in LIN: m["engagement"][str(l)]["m_changed"] = False
rc, o = run(raw, prot, m); chk("M unchanged -> H3 NOT TESTED, level 1 false", rc == 0 and o["status"]["H3"] == S.NOT_TESTED and not o["levels"]["1"])
m = copy.deepcopy(meta); m["e_final_changes_generation"][str(LIN[0])] = False
rc, o = run(raw, prot, m); chk("one lineage phase list unchanged -> level 2 false, 1 and 3 true", rc == 0 and o["levels"] == {"1": True, "2": False, "3": True})
r2 = copy.deepcopy(raw)
for r in r2:
    if r["arm"] == "E_FULL_G0" and r["task"] == "t00" and r["seed"] == 11 and r["lineage"] == 101: r["ops"] = 101
rc, o = run(r2, prot, meta); chk("determinism mismatch -> STOP", rc == 2 and "DETERMINISM" in o["STOPPED"])
rc, o = run(raw[1:], prot, meta); chk("missing raw row -> STOP", rc == 2)
rc, o = run(raw + raw[:1], prot, meta); chk("duplicate raw row -> STOP", rc == 2)
rc, o = run(raw, prot[1:], meta); chk("solved row without protected row -> STOP", rc == 2 and "no protected row" in o["STOPPED"])
p2 = copy.deepcopy(prot); p2[0]["program_sha256"] = "x"; rc, o = run(raw, p2, meta); chk("program_sha256 mismatch -> STOP", rc == 2 and "mismatch" in o["STOPPED"])
rc, o = run(raw, prot + prot[:1], meta); chk("duplicate protected row -> STOP", rc == 2)
r2 = [r for r in raw if r["arm"] != "ONE_SHOT_POOLED"]; rc, o = run(r2, [p for p in prot if p["arm"] != "ONE_SHOT_POOLED"], meta); chk("18 arms -> STOP", rc == 2)
r2 = copy.deepcopy(raw)
for r in r2:
    if r["arm"] == "E_FULL_G4" and r["task"] == "t24": r["ops"] = 40000
rc, o = run(r2, prot, meta)
chk("budget rule: 32 violations in E_FULL_G4, H1 mean drops by 1/25", rc == 0 and o["budget_violations"]["E_FULL_G4"] == 32 and abs(o["H1"]["mean"] - (0.8 - 0.04)) < 1e-12 and o["raw_vs_post"]["E_FULL_G4"]["raw"] == 1.0)
p2 = copy.deepcopy(prot)
for p in p2:
    if p["arm"] == "E_FULL_G4" and p["task"] == "t23": p["verdict"] = "FAIL"
    if p["arm"] == "E_FULL_G4" and p["task"] == "t22": p["verdict"] = "UNCHECKED"
rc, o = run(raw, p2, meta)
chk("protected FAIL zeroes, UNCHECKED stands", rc == 0 and o["protected_fail"]["E_FULL_G4"] == 32 and o["protected_unchecked"]["E_FULL_G4"] == 32 and abs(o["H1"]["mean"] - 0.76) < 1e-12)
r2 = copy.deepcopy(raw); r2[0]["solved"] = 1; rc, o = run(r2, prot, meta); chk("solved not a JSON bool -> STOP", rc == 2)
a, b = run(raw, prot, meta)[1], run(raw, prot, meta)[1]
chk("deterministic output", json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True))
print(f"SELF-TEST: {sum(res)}/{len(res)} {'PASS' if all(res) else 'FAIL'}")
sys.exit(0 if all(res) else 1)

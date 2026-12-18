"""Self-test for score_a.py on synthetic data (no real ITI-1 output is read).
Run: python3 -I tests/test_score_a.py   (from the ITI-1 folder). Exit 0 = all checks pass.
"""
import json, os, subprocess, sys, tempfile, hashlib, random

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCORER = os.path.join(HERE, "score_a.py")
ARMS = ["A_FROZEN"] + [f"E_FULL_G{g}" for g in range(5)] + ["D_SELF_S_G1", "D_SELF_S_G4", "ABL_NO_HISTORY_G4",
        "ABL_K1_G4", "C_RANDOM_MOD", "ABL_SHUFFLED_MOD", "B_PRIOR_ONLY", "F_HAND", "G_EXTRA_SEARCH",
        "SWAP_M0", "SWAP_M_E_G1", "SWAP_M_E_final", "ONE_SHOT_POOLED"]
LINS, SEEDS, TASKS = [11, 22, 33, 44, 55, 66, 77, 88], [1, 2, 3, 4], [f"t{i:02d}" for i in range(25)]


def make(rate, seed=0):
    rnd = random.Random(seed); rows = []; base = {}
    for a in ARMS:
        for l in LINS:
            for s in SEEDS:
                for t in TASKS:
                    ok = rnd.random() < rate(a)
                    if a == "A_FROZEN": base[(l, s, t)] = ok
                    if a == "E_FULL_G0": ok = base[(l, s, t)]          # determinism: G0 equals the frozen arm
                    prog = f"{a}|{l}|{s}|{t}"
                    rows.append({"lineage": l, "arm": a, "seed": s, "task": t, "solved": ok, "status": "ok",
                                 "ops": 100, "budget": 30000, "phase": "p", "strategy": "x", "cpu_s": 0.0,
                                 "program_sha256": hashlib.sha256(prog.encode()).hexdigest(), "program": prog})
    return rows


def prot_rows(rows, fail=lambda r: False):
    return [{"lineage": r["lineage"], "arm": r["arm"], "seed": r["seed"], "task": r["task"],
             "program_sha256": r["program_sha256"], "verdict": "FAIL" if fail(r) else "PASS"}
            for r in rows if r["solved"]]


def META(s_acc=3, m_chg=True, chg=True):
    return {"meta_ops": {}, "e_final_changes_generation": {str(l): (chg(l) if callable(chg) else chg) for l in LINS},
            "engagement": {str(l): {"s_edits_accepted": (s_acc(l) if callable(s_acc) else s_acc),
                                    "m_changed": (m_chg(l) if callable(m_chg) else m_chg)} for l in LINS}}


def run(rows, prot, meta=None):
    d = tempfile.mkdtemp()
    w = lambda n, xs: open(os.path.join(d, n), "w").write("".join(json.dumps(x) + "\n" for x in xs))
    w("h.jsonl", rows)
    if prot is not None: w("p.jsonl", prot)
    meta = meta or META()
    json.dump(meta, open(os.path.join(d, "m.json"), "w"))
    out = os.path.join(d, "o.json")
    r = subprocess.run([sys.executable, "-I", "-B", SCORER, os.path.join(d, "h.jsonl"), os.path.join(d, "m.json"),
                        os.path.join(d, "p.jsonl") if prot is not None else "-", out], capture_output=True, text=True)
    return r.returncode, (json.load(open(out)) if r.returncode == 0 else r.stderr)


fails = 0
def check(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ") + name); fails += 0 if cond else 1


# 1. strong effect: E_FULL_G4 and SWAP_M_E_final at 0.8, everything else 0.3; generations rise
gen = {"E_FULL_G0": .3, "E_FULL_G1": .42, "E_FULL_G2": .55, "E_FULL_G3": .67, "E_FULL_G4": .8}
rate = lambda a: gen.get(a, .8 if a == "SWAP_M_E_final" else .3)
rows = make(rate); rc, o = run(rows, prot_rows(rows))
check("strong effect runs", rc == 0)
if rc == 0:
    check("H1 passes with a large effect", o["H1"]["pass"] and o["H1"]["mean"] > .4)
    check("H2 passes", o["H2"]["pass"])
    check("H3 passes", o["H3"]["pass"])
    check("H4 passes (rising generations)", o["H4"]["pass"])
    check("levels 1 and 3 awarded", o["levels"]["1"] and o["levels"]["3"])
    check("schema keys present", set(o) >= {"H1", "H2", "H3", "H4", "levels", "budget_violations",
                                             "protected_fail", "protected_unchecked", "raw_vs_post"})

# 2. null: all arms equal -> nothing passes
rows0 = make(lambda a: .4, seed=1); rc, o = run(rows0, prot_rows(rows0))
check("null: no level", rc == 0 and not any(o["levels"].values()) and not o["H1"]["pass"])

# 3. protected FAIL zeroes cells: fail every E_FULL_G4 solve -> H1 cannot pass
rc, o = run(rows, prot_rows(rows, fail=lambda r: r["arm"] == "E_FULL_G4"))
check("protected FAIL applied", rc == 0 and not o["H1"]["pass"] and o["protected_fail"]["E_FULL_G4"] > 0)

# 4. budget rule: solved with ops > budget counts as unsolved
rb = [dict(r, ops=40000) if (r["arm"] == "E_FULL_G4" and r["solved"]) else r for r in rows]
rc, o = run(rb, prot_rows(rb))
check("budget rule applied", rc == 0 and o["budget_violations"]["E_FULL_G4"] > 0 and not o["H1"]["pass"])

# 5-8. errors that must stop the scorer
rc, _ = run(rows + [rows[0]], prot_rows(rows)); check("duplicate row is an error", rc != 0)
pr = prot_rows(rows); rc, _ = run(rows, pr[1:]); check("missing protected row is an error", rc != 0)
pr = prot_rows(rows); pr[0] = dict(pr[0], program_sha256="0" * 64); rc, _ = run(rows, pr)
check("program_sha256 mismatch is an error", rc != 0)
rm = [r for r in rows if r["arm"] != "F_HAND"]; rc, _ = run(rm, prot_rows(rm)); check("missing arm is an error", rc != 0)
rm = rows[:-1]; rc, _ = run(rm, prot_rows(rm)); check("missing row is an error", rc != 0)

# 9. Level 2 needs every lineage flag true
rc, o = run(rows, prot_rows(rows), META(chg=lambda l: l != 11)); check("level 2 needs all lineages changed", rc == 0 and not o["levels"]["2"])

# 10. engagement rule: E accepted 0 S edits in half the lineages -> H1/H2/H4 not met, labelled
rc, o = run(rows, prot_rows(rows), META(s_acc=lambda l: 0 if l <= 44 else 2))
check("engagement rule: no level when S edits did not engage", rc == 0 and not o["levels"]["1"]
      and o["status"]["H1"].startswith("NOT MET - mechanism did not engage"))
rc, o = run(rows, prot_rows(rows), META(s_acc=lambda l: 0 if l <= 33 else 2))
check("engagement: 3 of 8 without edits still counts as engaged", rc == 0 and o["levels"]["1"])
rc, o = run(rows, prot_rows(rows), META(m_chg=False))
check("H3 NOT TESTED when M never changed", rc == 0 and o["status"]["H3"].startswith("NOT TESTED") and not o["levels"]["1"])

# 11. determinism: E_FULL_G0 differing from A_FROZEN stops the scorer
rd = [dict(r, solved=not r["solved"]) if (r["arm"] == "E_FULL_G0" and r["task"] == "t00" and r["seed"] == 1 and r["lineage"] == 11) else r for r in rows]
rc, _ = run(rd, prot_rows(rd)); check("determinism failure stops scoring", rc != 0)

# 12. H4 needs >= 0.02 per transition: four tiny steps do not pass
gen2 = {"E_FULL_G0": .3, "E_FULL_G1": .3, "E_FULL_G2": .3, "E_FULL_G3": .3, "E_FULL_G4": .3}
rows3 = make(lambda a: gen2.get(a, .3), seed=5)
rows3 = [dict(r, solved=True) if (r["arm"] == "E_FULL_G%d" % 0 and False) else r for r in rows3]
rc, o = run(rows3, prot_rows(rows3)); check("flat generations: H4 not met", rc == 0 and not o["H4"]["pass"])

# 13. secondary contrasts and unchecked-as-zero are reported
rc, o = run(rows, prot_rows(rows))
check("secondaries reported", rc == 0 and "E4_minus_ONE_SHOT_POOLED" in o["secondary_contrasts"] and "H1" in o["unchecked_as_zero"])

print("ALL PASS" if fails == 0 else f"{fails} FAILED"); sys.exit(1 if fails else 0)

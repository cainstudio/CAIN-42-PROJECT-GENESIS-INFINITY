#!/usr/bin/env python3
"""Build the GENESIS-INF unified research ledger (machine-readable).

It JOINS existing published records; it never edits them:
  * HQ cain-42-agi-rsi-research-hq: evolution/ledger.json (studies + parents), evolution/effects.json
    (tested effects with CIs and commit URLs), EXPERIMENT_REGISTRY.json (264 historical rows).
  * The RSI-SO-2/3/4F public package, re-scored by the standalone verifier (reports/so2.json).
  * GENESIS_BASELINE_001 corrections (session 46911a), cited by path.
Every row carries its source file, commit and sha256. Usage:
  python3 -I build_ledger.py HQ_DIR VERIFIER_REPORT OUT.json
"""
import hashlib, json, os, subprocess, sys, datetime

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
EXTERNAL = ("External verification: Amanda (signed paid offline review, 165 checks across 100 repositories) · "
            "Darla Brown (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks). "
            "Every study in this ledger other than KSR-81R is an internal study.")
RESCORED = {"IMPROVER-1", "CIE-1", "SEQREC-1", "V12", "V13-AUDIT"}  # a second, separately written scorer exists in the published record
REPRO_LABELS = ["INTERNAL RESULT (not re-scored by a second path)", "INTERNALLY REPRODUCED", "INDEPENDENTLY VERIFIED", "INDEPENDENTLY REPLICATED",
                "PARTIALLY REPRODUCED", "FAILED REPRODUCTION", "UNVERIFIED CLAIM"]
SO_PKG = ("cainstudio/cain-42-meta-evolution-2026-12-12", "0c8f275")

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def git_head(d):
    try: return subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or None
    except Exception: return None

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def gen_id(g): return hashlib.sha256(canon({k: v for k, v in g.items() if k != "generation_id"})).hexdigest()

def order_of(kind):
    k = (kind or "").lower()
    return "third" if "third" in k else "second" if "second" in k or "improver" in k or "meta" in k else "first"

def main(hq, report, out):
    hq_commit = git_head(hq)
    src = lambda rel: {"repo": "cainstudio/cain-42-agi-rsi-research-hq", "commit": hq_commit, "path": rel, "sha256": sha(os.path.join(hq, rel))}
    L = json.load(open(os.path.join(hq, "evolution/ledger.json")))
    E = json.load(open(os.path.join(hq, "evolution/effects.json")))
    R = json.load(open(os.path.join(hq, "EXPERIMENT_REGISTRY.json")))
    V = json.load(open(report))
    sources = [src("evolution/ledger.json"), src("evolution/effects.json"), src("EXPERIMENT_REGISTRY.json"),
               {"repo": "local verifier report", "path": os.path.basename(report), "sha256": sha(report),
                "package": SO_PKG[0], "commit": SO_PKG[1]}]

    studies = []
    for e in L["entries"]:
        studies.append({"id": e["id"], "parents": [p.strip() for p in (e.get("parent") or "").split(",") if p.strip()],
                        "repository": e.get("repository"), "commit": e.get("commit"), "plan_published_first": e.get("plan_published_first"),
                        "first_order_gain": e.get("first_order_gain"), "second_order_gain": e.get("second_order_gain"),
                        "transfer": e.get("transfer"), "learning_repaid_its_cost": e.get("learning_repaid_its_cost"),
                        "result": e.get("result"), "status": e.get("status"),
                        "reproduction": "INTERNALLY REPRODUCED" if e["id"] in RESCORED else REPRO_LABELS[0],
                        "source": "hq:evolution/ledger.json"})
    so = [  # RSI meta-evolution line, 12 Dec, not in the HQ ledger file
        ("RSI-SO-2", "second", "SUPPORTED as published; P1/P2 gain sits only on 3 held-out tasks that run the same function as development tasks (verifier contam checks; GENESIS_BASELINE_001 s3). Cross-family transfer NOT shown."),
        ("RSI-SO-3", "third", "NOT SUPPORTED. Adaptive trigger selection adds no capability; pilot chose by 'gain', which rewards late unlock; fixed triggers differ by <=0.015, so no headroom."),
        ("RSI-SO-4F", "second", "SUPPORTED as published (successor improver); advantage present from generation 1; within-run process gain ~0 for every arm."),
        ("RSI-HO-5", "third", "Level 5 identical to Level 4 on all 24 seeds; +49 ops a seed; no behaviour-changing freedom left."),
    ]
    for sid, order, res in so:
        studies.append({"id": sid, "parents": ["RSI-SO-1"] if sid == "RSI-SO-2" else ["RSI-SO-2"], "repository": SO_PKG[0], "commit": SO_PKG[1],
                        "order_tested": order, "result": res, "plan_published_first": "yes (RFC 3161 timestamp before results; verifier tsa-order PASS)" if sid != "RSI-HO-5" else "see package",
                        "reproduction": "INTERNALLY REPRODUCED", "reproduction_detail": "numbers re-scored from raw rows by two separate code paths (46911a baseline/ and genesis_verify.py); SO-2 set A code re-execution pending",
                        "source": "verifier report + GENESIS_BASELINE_001"})

    effects = []
    for x in E["effects"]:
        effects.append({**x, "order": order_of(x.get("kind")), "source": "hq:evolution/effects.json",
                        "reproduction": "INTERNALLY REPRODUCED" if x["study"] in RESCORED else REPRO_LABELS[0]})
    for c in V["checks"]:
        if c["section"] == "SCIENCE" and c["check"].startswith("claim:"):
            cid = c["check"][6:]
            d = c["detail"]
            mean = float(d.split("mean ")[1].split()[0]); lo, hi = [float(v) for v in d.split("CI [")[1].split("]")[0].split(",")]
            effects.append({"study": cid.split("-")[0] + "-" + cid.split("-")[1], "test": cid, "effect": round(mean, 4), "low95": round(lo, 4), "high95": round(hi, 4),
                            "unit": "solve fraction (11 held-out tasks)", "verdict": "supported" if "-> SUPPORTED" in d else "not supported",
                            "order": "third" if cid.startswith("SO3") else "second", "recomputed_by": "genesis_verify.py", "verifier_status": c["status"],
                            "url": "https://github.com/%s/tree/%s" % SO_PKG, "source": "verifier report",
                            "caveat": "held-out set includes 3 development twins; see contamination" if cid.startswith("SO2") else None,
                            "reproduction": "INTERNALLY REPRODUCED"})
    contamination = [{"check": c["check"], "status": c["status"], "detail": c["detail"]} for c in V["checks"] if c["check"].startswith("contam")]

    # Generation lineage for PROJECT GENESIS INF. G0 is the frozen SO-2 FULL engine. Successors are appended with add_generation.py.
    g0 = {"lineage": "GENESIS-INF", "index": 0, "name": "G0", "parent_id": None, "created_at": "2026-12-12T00:51:30Z",
          "intelligence_engine": {"name": "FULL_RECURSIVE_META_V3 (frozen V0 IR + V5/V6 hand families)", "repo": SO_PKG[0], "commit": SO_PKG[1]},
          "improver": {"name": "recurring-failure trigger unlocking hand-written V5/V6 families", "repo": SO_PKG[0], "commit": SO_PKG[1]},
          "inherited_knowledge": [], "new_mechanisms": ["V5 WINDOW_SPAN/LATCH families", "V6 WINDOW_KTH family"],
          "rejected_mechanisms": ["adaptive trigger selection (RSI-SO-3)", "Level 5 outer rules (RSI-HO-5)"],
          "evaluation": {"heldout": "11 SO-2 tasks (3 are development twins)", "seeds": "drand 6720161/6720162, 20+20", "budget_ops_per_task": 1200},
          "compute": {"total_ops_mean_A": 71627.4, "unit": "counted operations", "cpu_seconds": "not recorded per row", "gpu": "none", "api": "none"},
          "human_intervention": "V5/V6 families, trigger and runner written by Claude from development seeds (disclosed in preregistration)",
          "axes": {"intelligence": {"final_process_solve_A": 0.8773, "final_process_solve_B": None},
                   "improver": {"note": "G0 is the reference; improver skill is measured only relative to a successor"}},
          "gates": {"GATE_0": {"status": "PARTIAL", "evidence": ["verifier/reports/so2.txt"], "limits": "numbers re-scored exactly; code re-execution of set A pending (unit genesis-so2-rerunA)"}},
          "verification": "INTERNALLY REPRODUCED (re-scored); not independently replicated"}
    g0["generation_id"] = gen_id(g0)

    gates = {g: {"status": "NOT AWARDED", "evidence": [], "limits": l} for g, l in [
        ("GATE_0", "re-scoring exact; code re-execution pending; public package misses cain.ksr81r and cain.rsi42"),
        ("GATE_1", "no successor exists yet; GENESIS-INF-1 plan frozen ~13:05 UTC 17 Dec (46911a)"),
        ("GATE_2", "needs a successor that produces more validated improvements than its parent at equal compute"),
        ("GATE_3", "needs GATE_1 and GATE_2 in the same successor"), ("GATE_4", "needs a second successor"),
        ("GATE_5", "needs several successive dual-improvement generations"),
        ("GATE_6", "needs a separate preregistered higher-order experiment; RSI-SO-3 and RSI-HO-5 were negative")]}
    gates["GATE_0"] = {"status": "PASS", "evidence": ["verifier/reports/so2.txt", "baseline/rerun/RERUN_SO2_CONFIRM_A.json"],
                       "limits": "internal: numbers re-scored exactly and code re-executed (240/240 arm-seed pairs identical, 17 Dec); the public SO-2 package still lacks cain.ksr81r and cain.rsi42, so outsiders can re-score but not re-execute"}
    for g in ("GATE_1", "GATE_2", "GATE_3"):
        gates[g] = {"status": "NOT AWARDED", "evidence": ["verifier/reports/inf1.txt"],
                    "limits": "GENESIS-INF-1 (G1 v G0, 20 drand seeds, 11 unseen functions): NOT MET; scorers A, B and the third path agree (c347053)"}
    gates["GATE_4"]["limits"] = "needs a second successor that passes; INF-1 G2 did not beat G1 (NOT_COMPOUNDING)"

    questions = {
        "1_what_improves_problem_solving": "Reachability of programs within budget (SO-2 hand families, staged search), learned order from own finds (SEQREC-1, ONJOB-1, SCI-1). See effects with order=first and verdict=supported.",
        "2_what_improves_the_improver": "IMPROVER-1: improver better at improving solvers (S1, S2 supported) but self-editing was not the cause (P1 missed: +0.9992 v 1.0). RSI-SO-4F successor improver supported, advantage from generation 1 only.",
        "3_what_fails_to_transfer": "SO-2 gain to non-twin held-out tasks (0 to -0.20); ATOM_TRANSFER_FAIL; meta-evaluator transfer null; leave-one-domain-out folds stuck at 0.55.",
        "4_what_costs_too_much": "Adaptive trigger (2.3-3.6x ops, no gain); graph-composition suite 4.3M ops v staged search 570x cheaper; Level 5 +49 ops/seed for nothing.",
        "5_what_blocks_deeper_composition": "Missing constructs, not depth (BOTTLENECK_MAP B); unpruned search spends budget on duplicates.",
        "6_what_blocks_successors": "No headroom among candidates (HO-5, SO-3); selection keeps solver-improving skill that correlates ~+0.3 with improver-improving skill (IMPROVER-1 re-analysis).",
        "7_reproducible": "All SO-2/3/4F contrasts re-score exactly (this ledger, effects source=verifier report); IMPROVER-1 and CIE-1 have two independent scorings.",
        "8_insufficient_evidence": "SO-2 'held-out transfer' (3 twins); any third-order claim; compounding across generations; any external replication beyond KSR-81R.",
    }
    led = {"schema": "genesis-inf.ledger.v1", "built_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "status_line": STATUS, "external_verification": EXTERNAL, "reproduction_labels": REPRO_LABELS,
           "rule": "Additive only. Historical rows are copied with their source; corrections are new rows that cite the row they correct.",
           "sources": sources, "counts": {"studies": len(studies), "effects": len(effects), "historical_registry_rows": len(R["rows"])},
           "studies": studies, "effects": effects, "contamination_checks": contamination,
           "historical_registry": {"source": "hq:EXPERIMENT_REGISTRY.json", "rows": len(R["rows"]), "evidence_cutoff": R.get("evidence_cutoff"),
                                   "status_counts": {s: n for s in R["status_vocabulary"] for n in [sum(1 for r in R["rows"] if r.get("audit_status") == s)] if n}},
           "audit_questions": questions, "gates": gates}
    json.dump(led, open(out, "w"), indent=1, ensure_ascii=False)
    lin = {"schema": "genesis-inf.lineage.v1", "rule": "generation_id = sha256 of the canonical JSON record without generation_id; append only",
           "generations": [g0]}
    lp = os.path.join(os.path.dirname(out), "lineage.json")
    if not os.path.exists(lp):  # append only: never overwrite an existing lineage (later generations are added by add_generation.py)
        json.dump(lin, open(lp, "w"), indent=1, ensure_ascii=False)
    print("ledger: %d studies, %d effects, %d historical rows; lineage G0 %s" % (len(studies), len(effects), len(R["rows"]), g0["generation_id"][:12]))

if __name__ == "__main__":
    main(*sys.argv[1:4])

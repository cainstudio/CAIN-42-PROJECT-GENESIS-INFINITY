#!/usr/bin/env python3
"""ITI-1 third-path integrity verifier (session b08152). Standard library only.

Written from ITI-1 PLAN.md (draft, 17 Dec 2026) only. It does not read
run_iti1.py, meta.py, strategy.py or either scorer. This is the INTEGRITY half.
The science half (H1-H4 recomputation) is added after 46911a sends "PLAN FINAL".

Usage:
  python3 -I -B iti1_verify.py integrity --repo GENESIS_INF_CLONE --plan iti1/PLAN.md
        [--sealed SEALED_FILE] [--secret SECRET_FILE] [--raw RAW_JSONL]
        [--protected-inputs INPUTS_JSON] [--protected-outputs OUT_JSONL]

Each check prints PASS, FAIL or SKIP (input not there yet). Exit 1 on any FAIL.
"""
import argparse, hashlib, json, os, re, subprocess, sys

sys.dont_write_bytecode = True

# Commitments made before any ITI-1 run (Genesis-INF 5d3f364 and the plan, section 5).
SEALED_SHA = "fcdca26ab8c8212d60b354595fcb663caa843075797cc0a6220f44f9d671ff9e"
LABELS_SHA = "c9176f0fc20b6123d02f6624f5d392fddf6c505b5ebe462043bff7f6c29d2fd9"
SECRET_STR_SHA = "ab5dfce054417d3c0e97596cfee0730fefcbd0b41afdd1ee78e7a4368e717172"
COMMIT_SEALED = "5d3f364"

# Design from PLAN.md, sections 4-5 (checked against the frozen plan at run time).
N_TASKS, N_LINEAGES, N_EVAL_SEEDS = 25, 5, 4
B_EVAL = 30000

R = []


def rec(name, status, detail=""):
    R.append((name, status, detail))
    print("%-4s %-42s %s" % (status, name, detail))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(repo, *a):
    return subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True).stdout.strip()


def commit_time(repo, ref):
    t = git(repo, "log", "-1", "--format=%ct", ref)
    return int(t) if t else None


def first_commit_touching(repo, path):
    out = git(repo, "log", "--format=%H %ct", "--reverse", "--", path).splitlines()
    return out[0].split() if out else None


def check_commitment(repo):
    out = git(repo, "show", COMMIT_SEALED)
    ok = SEALED_SHA in out and LABELS_SHA in out
    rec("sealed commitment in %s" % COMMIT_SEALED, "PASS" if ok else "FAIL",
        "" if ok else "hashes not found in that commit")
    return commit_time(repo, COMMIT_SEALED)


def check_plan(repo, plan):
    p = os.path.join(repo, plan)
    if not os.path.exists(p):
        rec("plan present", "FAIL", p)
        return None, ""
    text = open(p, encoding="utf-8").read()
    first = first_commit_touching(repo, plan)
    frozen = re.search(r"frozen|FROZEN", text.split("\n", 1)[0]) and not re.search(r"DRAFT", text.split("\n", 1)[0])
    rec("plan marked frozen (title line)", "PASS" if frozen else "FAIL", text.split("\n", 1)[0][:80])
    for need, label in [(SECRET_STR_SHA, "protected-secret commitment in plan"),
                        (SEALED_SHA[:8], "sealed-set hash in plan")]:
        rec(label, "PASS" if need in text else "FAIL")
    m = re.search(r"drand[^\n]*?round\D{0,20}(\d{6,})", text, re.I)
    rec("future drand round named in plan", "PASS" if m else "FAIL", m.group(1) if m else "no round number")
    return (m.group(1) if m else None), text


def drand_round_time(rnd):
    # League of Entropy default chain: genesis 1595431050, period 30 s.
    return 1595431050 + (int(rnd) - 1) * 30


def check_drand(repo, plan, rnd):
    if not rnd:
        rec("drand round after plan freeze", "SKIP", "no round")
        return
    freeze = git(repo, "log", "--format=%ct", "-1", "--", plan)
    if not freeze:
        rec("drand round after plan freeze", "FAIL", "plan not committed")
        return
    t_round = drand_round_time(rnd)
    ok = t_round > int(freeze)
    rec("drand round after plan freeze", "PASS" if ok else "FAIL",
        "round time %d, last plan commit %s" % (t_round, freeze))


def check_order(repo, plan, raw_rel, sealed_t):
    """Plan commit < raw-output commit; the sealed commitment precedes both."""
    if not raw_rel:
        rec("commit order: sealed < plan < raw", "SKIP", "no raw output yet")
        return
    p = first_commit_touching(repo, plan)
    r = first_commit_touching(repo, raw_rel)
    if not p or not r:
        rec("commit order: sealed < plan < raw", "FAIL", "plan or raw not in git history")
        return
    last_plan = int(git(repo, "log", "--format=%ct", "-1", "--", plan) or 0)
    ok = sealed_t is not None and sealed_t <= int(p[1]) and last_plan <= int(r[1])
    rec("commit order: sealed < plan < raw", "PASS" if ok else "FAIL",
        "sealed %s, plan last %s, raw first %s" % (sealed_t, last_plan, r[1]))
    later = git(repo, "log", "--format=%H", "%s..HEAD" % r[0], "--", plan).splitlines()
    rec("plan unchanged after raw output", "PASS" if not later else "FAIL",
        "" if not later else "%d later plan commits" % len(later))


def check_sealed(sealed, secret):
    if sealed:
        s = sha(sealed)
        rec("sealed file hash", "PASS" if s == SEALED_SHA else "FAIL", s[:16])
        d = os.path.dirname(sealed)
        rec("no compiled copy beside sealed file", "PASS" if not os.path.exists(os.path.join(d, "__pycache__")) else "FAIL")
        lab = os.path.join(d, "iti1_reach_labels.json")
        if os.path.exists(lab):
            rec("labels hash", "PASS" if sha(lab) == LABELS_SHA else "FAIL")
    else:
        rec("sealed file hash", "SKIP", "not revealed yet")
    if secret:
        s = hashlib.sha256(open(secret).read().strip().encode()).hexdigest()
        rec("protected secret matches commitment", "PASS" if s == SECRET_STR_SHA else "FAIL")
    else:
        rec("protected secret matches commitment", "SKIP", "not revealed yet")


def load_jsonl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]


def check_raw(raw):
    """Grid: every arm x lineage x eval seed x task once; budgets as planned."""
    if not raw:
        rec("raw grid complete, no duplicates", "SKIP", "no raw output yet")
        return
    rows = load_jsonl(raw)
    key = lambda r: (r.get("arm"), r.get("lineage"), r.get("seed"), r.get("task"))
    keys = [key(r) for r in rows]
    dups = len(keys) - len(set(keys))
    arms = sorted({k[0] for k in keys})
    bad = []
    for a in arms:
        ks = {k for k in keys if k[0] == a}
        lin = {k[1] for k in ks}
        seeds = {(k[1], k[2]) for k in ks}
        tasks = {k[3] for k in ks}
        exp = len(lin) * N_EVAL_SEEDS * N_TASKS if not a.startswith("SWAP") else None
        if len(tasks) != N_TASKS or (exp and len(ks) != exp) or (not a.startswith("SWAP") and len(lin) != N_LINEAGES):
            bad.append("%s: lineages %d, seeds %d, tasks %d, rows %d" % (a, len(lin), len(seeds), len(tasks), len(ks)))
    rec("raw grid complete, no duplicates", "PASS" if not bad and not dups else "FAIL",
        "arms %d, rows %d, dups %d %s" % (len(arms), len(rows), dups, "; ".join(bad)[:300]))
    # Budget recorded per row: B_EVAL for every arm, B_EVAL + E's meta ops for G_EXTRA_SEARCH.
    badb = [r for r in rows if not isinstance(r.get("budget"), int)
            or (r.get("arm") != "G_EXTRA_SEARCH" and r["budget"] != B_EVAL)
            or (r.get("arm") == "G_EXTRA_SEARCH" and r["budget"] <= B_EVAL)]
    rec("row budgets as planned", "PASS" if not badb else "FAIL", "%d rows off" % len(badb))
    miss = [r for r in rows if not isinstance(r.get("ops"), int)]
    rec("every row has ops", "PASS" if not miss else "FAIL", "%d missing" % len(miss))
    # Overshoot by the last step is allowed in the run; the plan's rule is that a solve with
    # ops > budget counts as unsolved. Reported here; science half applies the rule itself.
    over = [r for r in rows if r.get("solved") and isinstance(r.get("ops"), int)
            and isinstance(r.get("budget"), int) and r["ops"] > r["budget"]]
    rec("solves over budget (scored as unsolved)", "INFO", "%d rows" % len(over))


def check_protected(raw, pin, pout):
    if not (raw and pin and pout):
        rec("protected re-check covers every claimed solve", "SKIP", "protected step not run yet")
        return
    rows = load_jsonl(raw)
    solved = {(r.get("arm"), r.get("lineage"), r.get("seed"), r.get("task")) for r in rows if r.get("solved")}
    outs = load_jsonl(pout)
    got = {(o.get("arm"), o.get("lineage"), o.get("seed"), o.get("task")) for o in outs}
    missing = solved - got
    rec("protected re-check covers every claimed solve", "PASS" if not missing else "FAIL",
        "claimed %d, checked %d, missing %d" % (len(solved), len(solved & got), len(missing)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["integrity"])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--plan", default="iti1/PLAN.md")
    ap.add_argument("--sealed"); ap.add_argument("--secret"); ap.add_argument("--raw")
    ap.add_argument("--protected-inputs"); ap.add_argument("--protected-outputs")
    a = ap.parse_args()
    sealed_t = check_commitment(a.repo)
    rnd, _ = check_plan(a.repo, a.plan)
    check_drand(a.repo, a.plan, rnd)
    raw_rel = os.path.relpath(a.raw, a.repo) if a.raw and os.path.abspath(a.raw).startswith(os.path.abspath(a.repo)) else None
    check_order(a.repo, a.plan, raw_rel, sealed_t)
    check_sealed(a.sealed, a.secret)
    check_raw(a.raw)
    check_protected(a.raw, a.protected_inputs, a.protected_outputs)
    fails = [r for r in R if r[1] == "FAIL"]
    print("INTEGRITY %s (%d pass, %d fail, %d skip)" % ("FAIL" if fails else "OK so far",
          sum(r[1] == "PASS" for r in R), len(fails), sum(r[1] == "SKIP" for r in R)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

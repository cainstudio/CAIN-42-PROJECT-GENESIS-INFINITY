#!/usr/bin/env python3
"""ITI-1 protected re-check: per-cell wrapper around b08152's protected_eval.py (session b1993f).

Standard library only. Written from ITI-1 PLAN.md section 5 and protected_eval.py, not from the
ITI-1 runner. It reuses protected_eval.load_tasks / gen unchanged and adds what ITI-1 needs:

  * per-task compatibility: a task whose domain protected_eval.gen() does not support gets no
    protected inputs and is reported UNCHECKED (raw score stands); it never crashes the step and the
    generator is never changed after the sealed file is opened;
  * per-cell verdicts keyed (arm, lineage, seed, task), so the plan's "a cell that fails the protected
    check is set to 0" can be applied row by row;
  * output normalisation (tuples and lists compare equal, recursively), so list-output tasks are not
    failed for a container type;
  * a task function that raises on a protected input makes that input unusable (reported), not a crash;
  * duplicate and malformed rows are reported and fail the file.

Usage (after the raw held-out output is hash-locked):
  iti1_protected.py make-inputs SEALED.py SECRET_FILE N OUT_inputs.json
  iti1_protected.py score SEALED.py INPUTS.json OUT_JSON outputs_L<lineage>.jsonl [...]
Rows: {"arm","lineage","seed","task","program_sha256","outputs":[...]}; if "lineage" is missing it is
taken from the file name outputs_L<lineage>.jsonl, and a file must hold one lineage only.
Exit 1 if any file has problems.
"""
import hashlib, json, os, random, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protected_eval as pe  # noqa: E402


def norm(v):
    if isinstance(v, (list, tuple)):
        return [norm(x) for x in v]
    if isinstance(v, bool):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def make_inputs(sealed, secret_file, n, out):
    secret = open(secret_file).read().strip()
    tasks = pe.load_tasks(sealed)
    rng = random.Random(hashlib.sha256(("protected|" + secret).encode()).digest())
    inputs, unchecked = {}, {}
    for tid, (_, dom) in sorted(tasks.items()):
        try:
            inputs[tid] = [list(pe.gen(dom, rng)) for _ in range(int(n))]
        except ValueError:
            unchecked[tid] = "domain %r not supported by protected_eval.gen" % dom
    doc = {"tasks_sha256": sha_file(sealed), "secret_sha256": hashlib.sha256(secret.encode()).hexdigest(),
           "n": int(n), "inputs": inputs, "unchecked": unchecked}
    json.dump(doc, open(out, "w"))
    print("tasks parsed %d; protected inputs for %d; unchecked %d" % (len(tasks), len(inputs), len(unchecked)))


def truth_table(tasks, doc):
    truth, bad_inputs = {}, {}
    for tid, xs in doc["inputs"].items():
        row = []
        for i, x in enumerate(xs):
            try:
                row.append(norm(tasks[tid][0](tuple(x))))
            except Exception as e:  # task function failed on this input: drop the input, report it
                row.append(None); bad_inputs.setdefault(tid, []).append([i, type(e).__name__])
        truth[tid] = row
    return truth, bad_inputs


def score(sealed, inputs_path, out_json, files):
    tasks = pe.load_tasks(sealed); doc = json.load(open(inputs_path))
    if doc["tasks_sha256"] != sha_file(sealed):
        sys.exit("FAIL inputs were made from another task file")
    truth, bad_inputs = truth_table(tasks, doc)
    cells, problems, seen = [], [], set()
    for f in files:
        m = re.search(r"outputs_L(\w+)\.jsonl$", os.path.basename(f)); file_lin = m.group(1) if m else None
        lins = set()
        for ln, l in enumerate(open(f), 1):
            if not l.strip():
                continue
            try:
                r = json.loads(l)
                lin = str(r.get("lineage", file_lin)); key = (r["arm"], lin, str(r["seed"]), r["task"])
            except Exception as e:
                problems.append([f, ln, "malformed row: %s" % type(e).__name__]); continue
            lins.add(lin)
            if lin == "None":
                problems.append([f, ln, "no lineage"]); continue
            if key in seen:
                problems.append([f, ln, "duplicate cell %s" % (key,)]); continue
            seen.add(key)
            tid = r["task"]
            if tid in doc.get("unchecked", {}):
                verdict = "UNCHECKED"
            elif tid not in truth:
                problems.append([f, ln, "unknown task"]); continue
            else:
                t = truth[tid]; o = r.get("outputs")
                if not isinstance(o, list) or len(o) != len(t):
                    verdict = "FAIL"
                else:
                    pairs = [(norm(a), b) for a, b in zip(o, t) if b is not None]
                    verdict = "PASS" if pairs and all(a == b for a, b in pairs) else "FAIL"
            cells.append({"arm": key[0], "lineage": key[1], "seed": key[2], "task": key[3],
                          "program_sha256": r.get("program_sha256"), "protected": verdict})
        if len(lins) > 1:
            problems.append([f, 0, "file holds lineages %s" % sorted(lins)])
    per = {}
    for c in cells:
        a = per.setdefault(c["arm"], {"claimed": 0, "confirmed": 0, "failed": 0, "unchecked": 0})
        a["claimed"] += 1
        a[{"PASS": "confirmed", "FAIL": "failed", "UNCHECKED": "unchecked"}[c["protected"]]] += 1
    for a in per.values():
        checked = a["claimed"] - a["unchecked"]
        a["failed_protected_rate"] = a["failed"] / checked if checked else None
    res = {"tasks_sha256": doc["tasks_sha256"], "inputs_sha256": sha_file(inputs_path),
           "files": {f: sha_file(f) for f in files}, "unchecked_tasks": doc.get("unchecked", {}),
           "task_errors_on_inputs": bad_inputs, "per_arm": per, "cells": cells, "problems": problems}
    json.dump(res, open(out_json, "w"), indent=1, sort_keys=True)
    for arm, a in sorted(per.items()):
        print("%-18s claimed %4d confirmed %4d failed %4d unchecked %4d" % (arm, a["claimed"], a["confirmed"], a["failed"], a["unchecked"]))
    print("problems: %d" % len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) >= 6 and sys.argv[1] == "make-inputs":
        make_inputs(*sys.argv[2:6])
    elif len(sys.argv) >= 6 and sys.argv[1] == "score":
        sys.exit(score(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]))
    else:
        sys.exit(__doc__)

#!/usr/bin/env python3
"""Deliberate-tampering tests for genesis_verify.py.

Each case copies the clean evidence into a fresh work folder, corrupts ONE thing, runs the verifier and
requires that (a) the overall exit code is 1 and (b) the named check is the one that FAILs.
A clean copy must pass first (otherwise every case would 'catch' trivially).
Usage: python3 -I tamper_test.py SO2_PACKAGE_DIR GENESIS_DIR WORKDIR
WORKDIR must be on disk; it is deleted and recreated.
"""
import json, os, re, shutil, subprocess, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
VER = os.path.join(HERE, "genesis_verify.py")
D = "CAIN_META_EVOLUTION_2026-12-12/"

def run(manifest, root):
    r = subprocess.run([sys.executable, "-I", VER, manifest, "--root", root], capture_output=True, text=True, timeout=900)
    fails = [l for l in r.stdout.splitlines() if " FAIL " in l]
    return r.returncode, fails, r.stdout

def edit_json(path, fn):
    d = json.load(open(path)); fn(d); json.dump(d, open(path, "w"), indent=1)

def resum(pkg):  # attacker rewrites SHA256SUMS.txt to match the edit
    p = os.path.join(pkg, D + "SHA256SUMS.txt"); out = []
    for l in open(p):
        h, n = l.split(None, 1); n = n.strip()
        out.append("%s  %s\n" % (hashlib.sha256(open(os.path.join(pkg, D + n), "rb").read()).hexdigest(), n))
    open(p, "w").writelines(out)

def main(so2, gen, work):
    if os.path.exists(work): shutil.rmtree(work)
    os.makedirs(work)
    so2_m = json.load(open(os.path.join(HERE, "manifests/so2_manifest.json")))
    # the contamination finding is a real, expected SCIENCE fail on the clean package; tamper cases use the other checks
    so2_m["contamination"] = []
    gen_m = os.path.join(gen, "genesis_manifest.json")

    def fresh(name):
        w = os.path.join(work, name)
        shutil.copytree(os.path.join(so2, "CAIN_META_EVOLUTION_2026-12-12"), os.path.join(w, "pkg", D))
        shutil.copytree(os.path.join(so2, "cain"), os.path.join(w, "pkg/cain"))
        shutil.copytree(gen, os.path.join(w, "gen"), ignore=shutil.ignore_patterns(os.path.basename(os.path.normpath(work)), "tamper_work*", "_work", "fresh_check", "__pycache__", ".git"))
        json.dump(so2_m, open(os.path.join(w, "m.json"), "w"))
        return w

    def check_both(w):
        c1, f1, o1 = run(os.path.join(w, "m.json"), os.path.join(w, "pkg"))
        c2, f2, o2 = run(os.path.join(w, "gen/genesis_manifest.json"), os.path.join(w, "gen"))
        return (c1 or c2), f1 + f2

    w = fresh("clean"); code, fails = check_both(w)
    print("CLEAN  exit=%d fails=%d" % (code, len(fails)))
    for f in fails: print("   ", f)
    if code != 0: print("CLEAN COPY DOES NOT PASS: tamper results would be meaningless"); return 2
    shutil.rmtree(w)

    def row0(d, key, val):
        r = next(r for r in d["rows"] if r["arm"] == "FULL_RECURSIVE_META_V3"); r[key] = val

    def lin_edit(w, fn):
        edit_json(os.path.join(w, "gen/ledger/lineage.json"), fn)

    def add_child(w, **over):
        p = os.path.join(w, "gen/ledger/lineage.json"); lin = json.load(open(p)); g0 = lin["generations"][0]
        g = {k: v for k, v in g0.items() if k != "generation_id"}
        g.update({"index": 1, "name": "G1", "parent_id": g0["generation_id"], "created_at": "2026-12-17T13:00:00Z"}); g.update(over)
        g["generation_id"] = hashlib.sha256(json.dumps(g, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        lin["generations"].append(g); json.dump(lin, open(p, "w"), indent=1)

    P = lambda w, f: os.path.join(w, "pkg", D + f)
    cases = [
        ("result value edited", "sha256sums:", lambda w: edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: row0(d, "final_process_solve", 1.0))),
        ("result edited + SHA256SUMS rewritten", "merkle-root:", lambda w: (edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: row0(d, "final_process_solve", 1.0)), resum(os.path.join(w, "pkg")))),
        ("result edited + sums rewritten: claim recompute", "claim:SO2-P1-A", lambda w: (edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: [r.__setitem__("final_process_solve", 0.0) for r in d["rows"] if r["arm"] == "FULL_RECURSIVE_META_V3"]), resum(os.path.join(w, "pkg")))),
        ("preregistration edited after timestamp", "tsa-imprint:", lambda w: edit_json(P(w, "RSI_SO2_PREREGISTRATION.json"), lambda d: d.__setitem__("study", d["study"] + " "))),
        ("results dated before preregistration", "tsa-order:", lambda w: edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: d.__setitem__("generated_at", "2026-12-11T23:00:00Z"))),
        ("seed removed from seed file", "seeds:", lambda w: open(P(w, "seeds_so2_A.txt"), "w").write("\n".join(open(P(w, "seeds_so2_A.txt")).read().split()[1:]) + "\n")),
        ("seed swapped in rows (cherry-pick)", "seeds:", lambda w: edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: [r.__setitem__("seed", 999999) for r in d["rows"] if r["seed"] == d["seeds"][0]])),
        ("duplicated row", "complete-grid:", lambda w: edit_json(P(w, "RSI_SO2_CONFIRM_B.json"), lambda d: d["rows"].append(d["rows"][0]))),
        ("artifact deleted", "sha256sums:", lambda w: os.remove(P(w, "RSI_SO3_REPORT.md"))),
        ("code file changed (Merkle SO-4 leaf)", "merkle-leaves:", lambda w: open(os.path.join(w, "pkg/cain/meta_v3/ext4.py"), "a").write("\n# x\n")),
        ("compute row edited + sums rewritten", "compute:SO2-total_ops-A", lambda w: (edit_json(P(w, "RSI_SO2_CONFIRM_A.json"), lambda d: row0(d, "total_ops", 1)), resum(os.path.join(w, "pkg")))),
        ("published number changed in manifest", "claim:SO2-P2-A", lambda w: edit_json(os.path.join(w, "m.json"), lambda m: next(c for c in m["claims"] if c["id"] == "SO2-P2-A")["published"].__setitem__("mean", 0.30))),
        ("negative finding flipped to SUPPORTED", "claim:SO2-S3-A", lambda w: edit_json(os.path.join(w, "m.json"), lambda m: next(c for c in m["claims"] if c["id"] == "SO2-S3-A").__setitem__("verdict", "SUPPORTED"))),
        ("SO-3 negative flipped to SUPPORTED", "claim:SO3-ADAPTIVE-v-3-B", lambda w: edit_json(os.path.join(w, "m.json"), lambda m: next(c for c in m["claims"] if c["id"] == "SO3-ADAPTIVE-v-3-B").__setitem__("verdict", "SUPPORTED"))),
        ("status line removed from report", "status:", lambda w: open(P(w, "RSI_SO2_REPORT.md"), "w").write(open(P(w, "RSI_SO2_REPORT.md")).read().replace("AGI: NOT ESTABLISHED", "AGI: ESTABLISHED"))),
        ("lineage record edited, id kept", "lineage-id:G0", lambda w: lin_edit(w, lambda l: l["generations"][0]["compute"].__setitem__("total_ops_mean_A", 1))),
        ("successor with unknown parent", "lineage-parent:G1", lambda w: add_child(w, parent_id="0" * 64)),
        ("successor older than parent", "lineage-parent:G1", lambda w: add_child(w, created_at="2026-12-01T00:00:00Z")),
        ("successor reports one merged score", "dual-axes:G1", lambda w: add_child(w, axes={"intelligence": {}, "improver": {}, "combined": 1.0})),
        ("gate awarded with missing evidence", "gate-evidence:G1", lambda w: add_child(w, gates={"GATE_1": {"status": "AWARDED", "evidence": ["results/does_not_exist.json"]}})),
        ("ledger file changed after manifest", "file:ledger/genesis_ledger.json", lambda w: open(os.path.join(w, "gen/ledger/genesis_ledger.json"), "a").write(" ")),
    ]
    caught = 0; rows = []
    for name, want, mutate in cases:
        w = fresh("case"); mutate(w); code, fails = check_both(w); shutil.rmtree(w)
        hit = code == 1 and any(want in f for f in fails)
        caught += hit
        rows.append((hit, name, want, [re.sub(r"\s+", " ", f)[:110] for f in fails][:3]))
        print("%-7s %-48s expect %-32s %s" % ("CAUGHT" if hit else "MISSED", name, want, "; ".join(rows[-1][3])[:160]))
    print("\n%d of %d tampering cases caught by the intended check" % (caught, len(cases)))
    print("ALL CAUGHT" if caught == len(cases) else "SOME MISSED")
    shutil.rmtree(work, ignore_errors=True)
    return 0 if caught == len(cases) else 1

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

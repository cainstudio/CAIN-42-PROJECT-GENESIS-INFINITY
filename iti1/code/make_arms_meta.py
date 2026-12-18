"""Writes results/arms_meta.json (PLAN.md section 5) from build/L<k>/build.json files.
  python3 -I -B make_arms_meta.py OUT_JSON BUILD_DIR [BUILD_DIR ...]"""
import sys, json, os
out, dirs = sys.argv[1], sys.argv[2:]
meta, chg, eng = {}, {}, {}
for d in dirs:
    b = json.load(open(os.path.join(d, "build.json"))); L = str(b["lineage"]); A = b["arms"]
    meta[L] = {a: v["meta_ops"] for a, v in sorted(A.items())}
    g = A["E_FULL"]["gens"]
    chg[L] = g[-1]["S"]["phases"] != g[0]["S"]["phases"]
    # engagement (plan v4 section 6): accepted S edits of E's own rounds, and whether M ever changed from M0
    eng[L] = {"s_edits_accepted": sum(len(x.get("accepted", [])) for x in g[1:]),
              "m_changed": any(x["M"] != g[0]["M"] for x in g[1:])}
json.dump({"meta_ops": meta, "e_final_changes_generation": chg, "engagement": eng}, open(out, "w"), indent=1, sort_keys=True)
print("wrote", out, chg, eng)

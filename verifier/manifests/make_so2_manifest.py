"""Build the GENESIS-INF manifest for the public RSI-SO-2/3/4 package (cain-42-meta-evolution-2026-12-12).
Published numbers are copied from GENESIS_BASELINE_001 section 3 and RSI_SO2_REPORT.md; the verifier recomputes them."""
import json, sys
D = "CAIN_META_EVOLUTION_2026-12-12/"
m = {"schema": "genesis-inf.manifest.v1", "package": "cainstudio/cain-42-meta-evolution-2026-12-12",
     "package_commit": sys.argv[1] if len(sys.argv) > 1 else None, "package_root": ".",
     "sha256sums": [D + "SHA256SUMS.txt", {"file": D + "SHA256SUMS_SO4.txt", "base": "."}],
     "merkle": [{"file": D + "MERKLE.json", "leaves_from": D + "SHA256SUMS.txt", "rule": "hexname"}, {"file": D + "MERKLE_SO4.json", "base": ".", "rule": "dup-raw"}],
     "timestamps": [], "seeds": [], "claims": [], "compute": [], "contamination": [], "status_lines": []}
for pre, res in [("RSI_SO2_PREREGISTRATION", ["RSI_SO2_CONFIRM_A.json", "RSI_SO2_CONFIRM_B.json"]),
                 ("RSI_SO3_PREREGISTRATION", ["RSI_SO3_CONFIRM_A.json", "RSI_SO3_CONFIRM_B.json"]),
                 ("RSI_SO4_PREREGISTRATION", ["RSI_SO4_CONFIRM_A.json", "RSI_SO4_CONFIRM_B.json"]),
                 ("RSI_SO4_FINAL_PREREGISTRATION", ["RSI_SO4F_CONFIRM_A.json", "RSI_SO4F_CONFIRM_B.json"])]:
    m["timestamps"].append({"document": D + pre + ".json", "tsr": D + pre + ".tsr",
                            "frozen_at_field": "frozen_at", "must_precede": [D + r + ":generated_at" for r in res]})
for st, sets in [("so2", "AB"), ("so3", "AB"), ("so4", "AB"), ("so4f", "AB")]:
    for s in sets:
        res = {"so2": "RSI_SO2", "so3": "RSI_SO3", "so4": "RSI_SO4", "so4f": "RSI_SO4F"}[st] + "_CONFIRM_%s.json" % s
        m["seeds"].append({"file": D + "seeds_%s_%s.txt" % (st, s), "results": D + res, "arm_key": "so3_arm" if st == "so3" else "arm"})
F = "FULL_RECURSIVE_META_V3"
pub = {  # (control, sesoi, verdict, {set: (mean, lo, hi)})
 "P1": ("NO_V5_EVOLUTION", 0.05, "SUPPORTED", {"A": (0.2318, 0.1916, 0.2720), "B": (0.2318, 0.1941, 0.2696)}),
 "P2": ("FROZEN_META_NO_UPDATES", 0.05, "SUPPORTED", {"A": (0.2182, 0.1833, 0.2531), "B": (0.2318, 0.1851, 0.2786)}),
 "P3": ("COMPUTE_MATCHED_SEARCH_CONTROL", 0.10, "SUPPORTED", {"A": (0.4364, 0.4068, 0.4660), "B": (0.4364, 0.4009, 0.4718)}),
 "P4": ("HUMAN_DESIGNED_META", 0.10, "SUPPORTED", {"A": (0.4273, 0.3932, 0.4614), "B": (0.4318, 0.3956, 0.4680)}),
 "S3": ("NO_FAILURE_MEMORY", 0.0, "NOT SUPPORTED", {"A": (-0.0136, None, None), "B": (0.0091, None, None)}),
 "S4": ("NO_META_DIAGNOSIS", 0.0, "NOT SUPPORTED", {"A": (-0.0136, None, None), "B": (0.0091, None, None)}),
}
for pid, (ctl, sesoi, verdict, sets) in pub.items():
    for s, (mean, lo, hi) in sets.items():
        p = {"mean": mean}
        if lo is not None: p["ci"] = [lo, hi]
        m["claims"].append({"id": "SO2-%s-%s" % (pid, s), "family": "SO2-%s" % s, "results": D + "RSI_SO2_CONFIRM_%s.json" % s,
                            "metric": "final_process_solve", "arm": F, "control": ctl, "sesoi": sesoi, "verdict": verdict, "published": p})
for s, (mean, lo, hi) in {"A": (0.1818, 0.1050, 0.2587), "B": (0.2227, 0.1360, 0.3095)}.items():
    m["claims"].append({"id": "SO2-P5-%s" % s, "family": "SO2-%s" % s, "results": D + "RSI_SO2_CONFIRM_%s.json" % s,
                        "metric": "trajectory.4", "control_metric": "trajectory.0", "arm": F, "sesoi": 0.10,
                        "verdict": "SUPPORTED", "published": {"mean": mean, "ci": [lo, hi]}})
for s in "AB":
    for ctl in ("FIXED_TRIGGER_1", "FIXED_TRIGGER_2", "FIXED_TRIGGER_3"):
        m["claims"].append({"id": "SO3-ADAPTIVE-v-%s-%s" % (ctl[-1], s), "family": "SO3-%s" % s, "results": D + "RSI_SO3_CONFIRM_%s.json" % s,
                            "arm_key": "so3_arm", "metric": "final_process_solve", "arm": "ADAPTIVE_TRIGGER", "control": ctl,
                            "sesoi": 0.03, "verdict": "NOT SUPPORTED"})
for s in "AB":
    m["compute"].append({"id": "SO2-total_ops-" + s, "results": D + "RSI_SO2_CONFIRM_%s.json" % s, "row_field": "total_ops",
                         "summary_file": D + "COMPUTE_ACCOUNTING.json", "summary_path": "salts.%s.{arm}.total_ops" % s, "tol": 0.051})
m["contamination"].append({"id": "SO2-heldout-v-dev", "development": [{"module": "cain/meta_v3/newbench.py", "id_regex": "^nb_dev_"}],
                           "heldout": {"module": "cain/meta_v3/newbench.py", "id_regex": "^nb_(?!dev_)"}})
m["status_lines"].append({"file": D + "RSI_SO2_REPORT.md", "must_contain": ["AGI: NOT ESTABLISHED"]})
json.dump(m, open(sys.argv[2] if len(sys.argv) > 2 else "so2_manifest.json", "w"), indent=1)

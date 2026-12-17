#!/usr/bin/env python3
"""SELFMOD-1 preflight verifier. Standard library only.

Verifies the frozen execution package matches CANONICAL_EXECUTION_MANIFEST.json and
that the protected (sealed) artifacts are present and intact. FAILS CLOSED: any mismatch
exits nonzero and prevents execution.

usage: preflight_verify.py [SELF_MOD_DIR] [SEALED_DIR]
"""
import sys, os, json, hashlib

selfmod_dir = sys.argv[1] if len(sys.argv) > 1 else "."
sealed_dir = sys.argv[2] if len(sys.argv) > 2 else "/root/cain-work/genesis-infinity-20261217/sealed"

manifest = json.load(open(os.path.join(selfmod_dir, "CANONICAL_EXECUTION_MANIFEST.json")))

errors = []

def h(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

# 1. frozen artifacts
for fname, want in manifest["frozen_artifacts"].items():
    p = os.path.join(selfmod_dir, fname)
    if not os.path.exists(p):
        errors.append(f"MISSING {fname}")
        continue
    got = h(p)
    if got != want:
        errors.append(f"HASH MISMATCH {fname}: {got[:12]} != {want[:12]}")

# 2. protected artifacts (hash only; never read contents)
PROTECTED_FILES = {
    "sealed_heldout": "selfmod1_heldout.py",
    "reach_labels": "selfmod1_reach_labels.json",
}
for key, want in manifest["protected_artifacts"].items():
    p = os.path.join(sealed_dir, PROTECTED_FILES[key])
    if not os.path.exists(p):
        errors.append(f"MISSING protected {key}")
        continue
    got = h(p)
    if got != want:
        errors.append(f"PROTECTED HASH MISMATCH {key}")

# 3. arms present in scorer (interface check)
scorer = open(os.path.join(selfmod_dir, "scorer.py")).read()
for arm in manifest["arms"]:
    if arm not in scorer:
        errors.append(f"ARM MISSING in scorer.py: {arm}")

# 4. seeds count
try:
    n_seeds = len([x for x in open(os.path.join(selfmod_dir, "seeds.txt")).read().split()])
    if n_seeds != manifest["parameters"]["n_seeds"]:
        errors.append(f"seed count {n_seeds} != {manifest['parameters']['n_seeds']}")
except FileNotFoundError:
    errors.append("seeds.txt missing")

if errors:
    print("PREFLIGHT FAILED")
    for e in errors:
        print("  -", e)
    sys.exit(1)

print("PREFLIGHT PASS")
print("  frozen artifacts:", len(manifest["frozen_artifacts"]), "verified")
print("  protected artifacts: 2 verified (hash only)")
print("  arms:", ",".join(manifest["arms"]))
print("  seeds:", manifest["parameters"]["n_seeds"])
print("  memory_only_limitation:", manifest["memory_only_limitation"])

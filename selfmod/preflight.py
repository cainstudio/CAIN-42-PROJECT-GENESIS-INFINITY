#!/usr/bin/env python3
"""SELFMOD-1 preflight verifier. Stdlib-only. Fails closed: any frozen-hash mismatch
aborts with non-zero exit. Verifies hashes WITHOUT reading protected task content."""
import sys, os, hashlib, json

DIR = os.path.dirname(os.path.abspath(__file__))

# Frozen code hashes from PREREGISTRATION.md section 9.
FROZEN = {
    "strategy_lang.py": "6762a140bef73e9c50155a7b48fae03eaa561bce9c40f62ebc983b90c5091675",
    "selfmod.py": "de78a73ab0cbe31eef1c19f5437531261027c79563ce0de72c0958d2ced4d4e5",
    "arms.py": "bf168a9fa2da3ac86042e7211aeb43b227f647c485c57cfe7127ae257260829a",
    "scorer.py": "dbb1d84a2be0099ea53e13b9dae51260650cf8a7367befd491a7903ae783d5a9",
    "equivalence_check.py": "0c448c67444c7f92d580a9377398d5ce0e9a68c53b59fef6ecf01a95818cd99a",
    "FROZEN_RANDOMNESS.txt": "657f56a6b535c270258aa4f7968fb551d2ba772f6578e549a42d5ca8bb7bb247",
    "seeds.txt": "d708f09306fd9e3f7a65cd4defcd825e45f9c811bf1349b02581724e9cb35dfa",
}

# Sealed held-out commitment (hash only; content is never read by this script).
SEALED_DIR = "/root/cain-work/genesis-infinity-20261217/sealed"
HELDOUT_SHA = "8924336760e72510dc66b1bd516de04742dd393781910ecc8a81b84a17e5f9a1"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    errors = []
    # 1. frozen code files
    for name, want in FROZEN.items():
        p = os.path.join(DIR, name)
        if not os.path.exists(p):
            errors.append(f"MISSING {name}")
        elif sha(p) != want:
            errors.append(f"HASH MISMATCH {name}")
    # 2. held-out commitment (hash only)
    hp = os.path.join(SEALED_DIR, "selfmod1_heldout.py")
    if not os.path.exists(hp):
        errors.append("MISSING sealed held-out file")
    elif sha(hp) != HELDOUT_SHA:
        errors.append("HELDOUT HASH MISMATCH (commitment broken)")
    # 3. runner governance: the runner must be present AND frozen-listed before execution
    runner = os.path.join(DIR, "run_selmod1.py")
    if not os.path.exists(runner):
        errors.append("MISSING canonical runner run_selmod1.py")
    else:
        errors.append("GOVERNANCE: runner run_selmod1.py is NOT in the frozen hash list "
                      "(sha256 " + sha(runner) + "). Freeze + commit it before execution.")

    print(json.dumps({"errors": errors, "status": "PASS" if not errors else "FAIL_CLOSED"},
                     indent=2))
    sys.exit(0 if not errors else 1)

if __name__ == "__main__":
    main()

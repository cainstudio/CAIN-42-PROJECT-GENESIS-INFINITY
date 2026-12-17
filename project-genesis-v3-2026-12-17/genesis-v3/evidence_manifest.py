"""GENESIS V4 unified evidence pipeline (Mission 8). Stdlib only.
Produces a SHA-256 manifest (per-file hash + a single root hash over sorted filename+hash pairs)
and an additive machine-readable evidence index. New findings are additive and traceable; previous
manifest entries are never removed from history.
usage: evidence_manifest.py OUT_MANIFEST_JSON ROOT [ROOT ...]
"""
import sys, json, hashlib, os

roots = sys.argv[2:]
manifest = {"files": {}, "roots": roots}

def h(b):
    return hashlib.sha256(b).hexdigest()

for root in roots:
    for dp, _, fns in os.walk(root):
        if "/.git" in dp or dp.endswith("/.git"):
            continue
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            try:
                with open(p, "rb") as f:
                    data = f.read()
            except Exception as e:
                manifest["files"][p] = {"error": str(e)}
                continue
            manifest["files"][p] = dict(sha256=h(data), bytes=len(data))

# root hash over (path, sha256) sorted pairs -> deterministic, order-independent of walk
pairs = sorted(f"{p}\0{meta.get('sha256', 'ERR')}" for p, meta in manifest["files"].items())
manifest["root_sha256"] = h("\n".join(pairs).encode())

# additive index: keep prior manifest entries if an index already exists
idx_path = sys.argv[1].replace(".json", ".index.json")
try:
    index = json.load(open(idx_path))
except Exception:
    index = {"experiments": [], "history": []}

for p in sorted(manifest["files"]):
    meta = manifest["files"][p]
    if "sha256" not in meta:
        continue
    rec = {"path": p, "sha256": meta["sha256"], "bytes": meta["bytes"],
           "manifest_root": manifest["root_sha256"]}
    if rec not in index["history"]:
        index["history"].append(rec)

index["latest_root_sha256"] = manifest["root_sha256"]
index["n_files"] = len(manifest["files"])

json.dump(manifest, open(sys.argv[1], "w"), indent=1, sort_keys=True)
json.dump(index, open(idx_path, "w"), indent=1, sort_keys=True)
print(json.dumps({"root_sha256": manifest["root_sha256"], "n_files": len(manifest["files"]),
                  "manifest": sys.argv[1], "index": idx_path}, indent=1))

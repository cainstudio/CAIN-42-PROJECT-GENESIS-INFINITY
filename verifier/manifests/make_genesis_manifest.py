"""Write genesis_manifest.json for this package: hashes of ledger + verifier files, lineage, status lines. Run from package root."""
import hashlib, json, os
FILES = ["ledger/genesis_ledger.json", "ledger/lineage.json", "ledger/build_ledger.py", "ledger/add_generation.py",
         "verifier/genesis_verify.py", "verifier/tamper_test.py", "verifier/manifests/so2_manifest.json",
         "verifier/manifests/make_so2_manifest.py", "verifier/reports/so2.txt", "verifier/reports/so2.json"]
FILES += [f for f in ("verifier/manifests/inf1_contamination.json", "verifier/reports/inf1_contamination.txt", "verifier/reports/tamper.txt", "verifier/README.md", "verify.sh") if os.path.exists(f)]
m = {"schema": "genesis-inf.manifest.v1", "package_root": ".",
     "files": [{"path": f, "sha256": hashlib.sha256(open(f, "rb").read()).hexdigest()} for f in FILES],
     "lineage": ["ledger/lineage.json"],
     "status_lines": [{"file": "ledger/genesis_ledger.json", "must_contain": ["AGI: NOT ESTABLISHED", "RSI: EXPERIMENTAL", "LEVEL E: NOT ESTABLISHED"],
                       "must_not_contain": ["0 replications", "\"INDEPENDENTLY REPLICATED\": 0"]}]}
json.dump(m, open("genesis_manifest.json", "w"), indent=1); print(len(FILES), "files")

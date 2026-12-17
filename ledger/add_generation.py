#!/usr/bin/env python3
"""Append one generation to lineage.json (append only). The new record must name its parent by id.
Usage: python3 -I add_generation.py lineage.json new_generation.json
The record needs: lineage, index, name, parent_id, created_at, intelligence_engine, improver, inherited_knowledge,
new_mechanisms, rejected_mechanisms, evaluation, compute, human_intervention, axes{intelligence, improver}, gates, verification.
"""
import hashlib, json, sys
REQ = ["lineage", "index", "name", "parent_id", "created_at", "intelligence_engine", "improver", "inherited_knowledge",
       "new_mechanisms", "rejected_mechanisms", "evaluation", "compute", "human_intervention", "axes", "gates", "verification"]
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
lin = json.load(open(sys.argv[1])); g = json.load(open(sys.argv[2]))
miss = [k for k in REQ if k not in g]
if miss: sys.exit("missing fields: %s" % miss)
if "combined" in g["axes"] or not {"intelligence", "improver"} <= set(g["axes"]): sys.exit("axes must be exactly intelligence and improver, never combined")
ids = {x["generation_id"]: x for x in lin["generations"]}
p = ids.get(g["parent_id"])
if not p or p["index"] != g["index"] - 1 or p["lineage"] != g["lineage"]: sys.exit("parent not found or wrong index/lineage")
g.pop("generation_id", None); g["generation_id"] = hashlib.sha256(canon(g)).hexdigest()
lin["generations"].append(g); json.dump(lin, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print("added", g["name"], g["generation_id"])

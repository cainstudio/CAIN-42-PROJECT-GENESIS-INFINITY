"""ITI-1 protected-check harness (b5544a). Runs every claimed-solved program of a held-out run on the
protected inputs and writes one outputs file per lineage in protected_eval.py's format.
  python3 -I -B protected_harness.py RERUN HELDOUT_JSONL INPUTS_JSON OUT_DIR
Reads no sealed file: the inputs file comes from the protected checker after the raw output is hash-locked."""
import sys, os, json, collections
rerun, raw, inputs, out_dir = sys.argv[1:5]
sys.path.insert(0, rerun); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy as ST
doc = json.load(open(inputs)); inp = doc["inputs"]
skip = set(doc.get("unchecked") or [])           # tasks the protected checker marked unsupported: no outputs written
os.makedirs(out_dir, exist_ok=True)
files, n = {}, collections.Counter()
for line in open(raw):
    r = json.loads(line)
    if not r["solved"] or r["task"] in skip or r["task"] not in inp or not isinstance(inp[r["task"]], list):
        continue
    L = r["lineage"]
    if L not in files:
        files[L] = open(os.path.join(out_dir, f"outputs_L{L}.jsonl"), "w")
    outs = []
    for x in inp[r["task"]]:
        v = ST._run(r["program"], tuple(x))
        outs.append(list(v) if isinstance(v, tuple) else v)
    files[L].write(json.dumps({"arm": r["arm"], "seed": r["seed"], "task": r["task"],
                               "program_sha256": r["program_sha256"], "outputs": outs}) + "\n")
    n[L] += 1
for f in files.values():
    f.close()
print("wrote", dict(n))

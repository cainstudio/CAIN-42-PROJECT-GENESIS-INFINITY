#!/bin/bash
# ITI-1 full run (b5544a). Usage: run_full.sh L DRAND_ROUND   (run under flock /root/cain-work/heavy.lock)
set -eu
cd /root/cain-work/iti1-b5544a-20261218
L=$1; ROUND=$2
R=/root/cain-work/project-genesis-recursive-improver-20261217/rerun
SEALED=/var/lib/cain-sealed-57478bde3e79/iti1_heldout.py
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results build
echo "START $(date -u +%FT%TZ)" >> results/STATUS
curl -sf "https://api.drand.sh/public/$ROUND" > results/drand_round.json
python3 -I - "$L" > results/seeds.json <<'PY'
import json, sys, hashlib
d = json.load(open("results/drand_round.json")); rand = d["randomness"].lower(); L = int(sys.argv[1])
f = lambda s: int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)
print(json.dumps({"round": d["round"], "randomness": rand,
                  "lineage_seeds": [f(f"{rand}|iti1|lineage|{k}") for k in range(L)],
                  "eval_seeds": [f(f"{rand}|iti1|eval|{j}") for j in range(4)]}))
PY
python3 -I -c 'import json;d=json.load(open("results/seeds.json"));print(*d["eval_seeds"])' > results/eval_seeds.txt
mapfile -t LS < <(python3 -I -c 'import json;print(*json.load(open("results/seeds.json"))["lineage_seeds"],sep="\n")')
# build: 2 at a time
for ((i=0; i<${#LS[@]}; i+=2)); do
  for s in "${LS[@]:i:2}"; do
    ( python3 -B run_iti1.py build $R $s build/L$s > build/L$s.log 2>&1 && echo "BUILT $s $(date -u +%TZ)" >> results/STATUS || echo "BUILD_FAIL $s" >> results/STATUS ) &
  done; wait
done
grep -q BUILD_FAIL results/STATUS && exit 1
# held-out eval: lineages split over 2 processes, then concatenated
A=(); B=(); for ((i=0; i<${#LS[@]}; i++)); do if ((i%2==0)); then A+=(build/L${LS[i]}); else B+=(build/L${LS[i]}); fi; done
ja=$(IFS=,; echo "${A[*]}"); jb=$(IFS=,; echo "${B[*]}")
python3 -B run_iti1.py eval $R $SEALED "$ja" results/eval_seeds.txt results/heldout_part0.jsonl > results/eval0.log 2>&1 &
p0=$!
if [ -n "$jb" ]; then python3 -B run_iti1.py eval $R $SEALED "$jb" results/eval_seeds.txt results/heldout_part1.jsonl > results/eval1.log 2>&1 & p1=$!; wait $p1; fi
wait $p0
cat results/heldout_part*.jsonl > results/heldout.jsonl
python3 -I -B make_arms_meta.py results/arms_meta.json build/L*/ >> results/STATUS
echo "RAW_DONE $(date -u +%FT%TZ) $(sha256sum results/heldout.jsonl | cut -c1-64)" >> results/STATUS

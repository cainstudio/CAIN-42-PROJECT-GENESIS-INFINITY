#!/bin/bash
# GENESIS-INF-1 final run. Resumable. Uses cain-heavy (one heavy job at a time).
set -e
trap "kill -CONT 11094 11097 11098 2>/dev/null" EXIT   # resume the paused SO-2 re-run when INF-1 ends
P=/root/cain-work/project-genesis-recursive-improver-20261217; cd $P/inf1; mkdir -p results
R=$P/publish/CAIN-42-PROJECT-GENESIS-INFINITY
(cd $P/inf1 && sha256sum -c $R/MANIFEST_INF1_PLAN.sha256) > results/frozen_check.txt
H="systemd-run --scope --quiet -p MemoryMax=600M -p MemorySwapMax=400M nice -n 15"
[ -s results/lineage.json ] || $H python3 -I lineage.py $P/rerun results/lineage.json 60000 610001,610002,610003,610004,610005 620001,620002,620003,620004,620005 > results/lineage.log 2>&1
until curl -sf --max-time 20 https://api.drand.sh/public/6736165 -o results/drand_6736165.json; do sleep 30; done
python3 -I seeds.py $(python3 -I -c "import json;print(json.load(open('results/drand_6736165.json'))['randomness'])") > results/seeds.txt
$H python3 -I run_heldout.py $P/rerun results/lineage.json results/seeds.txt results/heldout.jsonl 60000 > results/heldout.log 2>&1
$H python3 -I run_improver.py $P/rerun results/lineage.json 630001,630002,630003,630004,630005,630006,630007,630008,630009,630010 results/improver.jsonl 60000 > results/improver.log 2>&1
sha256sum results/*.jsonl results/lineage.json results/seeds.txt results/drand_6736165.json > results/RAW_SHA256.txt
echo FINISHED > results/DONE

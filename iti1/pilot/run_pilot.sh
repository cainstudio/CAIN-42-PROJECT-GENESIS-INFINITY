#!/bin/bash
# ITI-1 development pilot (b5544a, 18 Dec 2026). Development tasks only; never reads the sealed set.
# Pilot config (--pilot: N_INST 8, caps reduced, GENS 2), 4 lineages 9101-9104, 2 at a time.
set -u
cd /root/cain-work/iti1-b5544a-20261218
R=/root/cain-work/project-genesis-recursive-improver-20261217/rerun
export PYTHONDONTWRITEBYTECODE=1
echo 9001 9002 > pilot/deveval_seeds.txt
run_lin() { L=$1
  python3 -B run_iti1.py build $R $L pilot/L$L --pilot > pilot/L$L.build.log 2>&1 || { echo "BUILD_FAIL $L" >> pilot/STATUS; return; }
  python3 -B run_iti1.py eval $R DEV pilot/L$L pilot/deveval_seeds.txt pilot/L$L.deveval.jsonl > pilot/L$L.eval.log 2>&1 || { echo "EVAL_FAIL $L" >> pilot/STATUS; return; }
  echo "DONE $L $(date -u +%H:%M:%S)" >> pilot/STATUS; }
date -u +"START %H:%M:%S" > pilot/STATUS
run_lin 9101 & run_lin 9102 & wait
run_lin 9103 & run_lin 9104 & wait
echo "ALL_DONE $(date -u +%H:%M:%S)" >> pilot/STATUS

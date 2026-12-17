#!/bin/bash
cd /root/cain-work/project-genesis-recursive-improver-20261217/rerun
/usr/local/sbin/cain-heavy python3 -I cain/meta_v3/run_experiment.py --set so2_confirmA --seeds seeds_so2_A.txt --out RERUN_SO2_CONFIRM_A --workers 2 > runA.log 2>&1
echo EXIT $? >> runA.log

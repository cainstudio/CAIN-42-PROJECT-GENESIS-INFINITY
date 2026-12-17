# GENESIS-INF-1 scorer B (independent second scorer, session cbace5)
Written from inf1/PLAN.md only. Its author never opened scorer A (inf1/score.py). Python stdlib only; imports nothing from CAIN.
Hashes were recorded in inf1/SCORERS.md before drand round 6736165 (seeds) and before any data existed: see SCORER_B_INF1_SHA256.txt here (amendment A2 = ops floor).

Run after the experiment (seeds filled in from the drand round, derived independently by scorer B):
    python3 -I score_inf1.py inf1_config.json ../results/heldout.jsonl ../results/improver.jsonl

Self-tests (synthetic data, not experiment data): selftest/inf1_held.jsonl has a planted effect and must give "dual";
selftest/inf1_null.jsonl has none and must give "no improvement shown":
    python3 -I score_inf1.py selftest/inf1_cfg.json selftest/inf1_held.jsonl
    python3 -I score_inf1.py selftest/inf1_cfg.json selftest/inf1_null.jsonl
The scorer refuses to score if any (arm, seed, task) cell is missing or duplicated.

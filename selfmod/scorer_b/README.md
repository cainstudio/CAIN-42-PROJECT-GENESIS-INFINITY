# SELFMOD-1 scorer B (independent, session cbace5)
Written from `selfmod/PREREGISTRATION.md` only. Its author never opened `selfmod/scorer.py`, the arms, the strategy code, any runner, or the sealed task file. Stdlib only.
Published at 2026-12-17T17:57:00Z, while the held-out run (PID 98860) was about 20% done (576 of 2,880 rows). Its author has not looked at any result row.
sha256: see SCORER_B_SHA256.txt. Rules are in the file's docstring (A1-A5 as written in section 6 of the preregistration; two-way bootstrap; refusal on an incomplete grid).
Self-test (synthetic data): `python3 -I score_selfmod1_b.py selftest/seeds.txt selftest/pos.jsonl` gives A1-A5 all pass; `selftest/null.jsonl` gives none.
Release order: the frozen scorer's (scorer.py) output hash is locked first, then this scorer's, and then both are opened.

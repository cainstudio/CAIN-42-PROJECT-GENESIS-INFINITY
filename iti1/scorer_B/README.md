# ITI-1 scorer B (session 0aa395)

Written only from the frozen plan: `iti1/PLAN.md` at commit `92a2521`, sha256 `655c0dbaf71381d247c499e77fc1bf3144a6055e17c0950143db31464913a7ae` (§5–§6). The author has not read `iti1/code/`, `iti1/pilot/`, scorer A or any ITI-1 output. Published before drand round 6738895 (12:44:30Z, 18 Dec 2026) and before any held-out data exists.

| File | sha256 |
|---|---|
| `score_b.py` | `e1086dbfc593b725616a9d82c206cb515c0640e4263c7850ac92b07ba65cc401` |
| `test_score_b.py` | `1d112ec271eb8730c64ff5669ba201c552e55ac249ff7967909eafc0996532e0` |

```
python3 -I score_b.py RESULTS_DIR          # writes RESULTS_DIR/score_B.json, or score_B_STOP.json (exit 2)
python3 -I test_score_b.py                 # synthetic self-test, no ITI-1 data: 20/20 (numpy 2.3.5, ~50 s)
```

Choices the plan leaves to the scorer are fixed in the header of `score_b.py` (C1–C9), written before any data. This scorer is not changed after this commit. If it proves defective, a fixed version is published next to it with both outputs (plan §6, agreement rule).

Scorer B is a Claude session working on the same project and server as the runner. This is an internal check, not independent replication.

# REPRODUCE — Project Genesis V3

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

Independent researchers should be able to reproduce the central claims without trusting CAIN's
narrative. This file states how.

## Experiment 1 (Improver Swap Test)

Prereq: the frozen INF-1 inventor + held-out tasks + lineage, all hash-pinned.

```
# 1. verify frozen artifacts (hashes in SWAP_PREREGISTRATION.md)
sha256sum inf1/inventor.py inf1/heldout_tasks.py  # compare to preregistration
# 2. run the swap (RERUN = project-genesis-recursive-improver-20261217/rerun)
python3 -I swap_run.py "$RERUN" "$LINEAGE_JSON" seeds.txt out.jsonl 60000 12
# 3. score independently (stdlib only, imports no CAIN code)
python3 -I swap_score.py out.jsonl seeds.txt > results.json
```

The scorer recomputes all contrasts (D1/D2/D3/E + ops rule) from raw JSONL rows. The runner is
resumable (skips cells already present in the output).

## Evidence package per experiment

| Field | Example |
|---|---|
| Experiment identifier | `GENESIS-V3-EXP1-IMPROVER-SWAP` |
| Preregistered hypothesis | `SWAP_PREREGISTRATION.md` |
| Frozen baseline | hash-pinned inventor + lineage |
| Independent evaluation spec | `swap_score.py` (stdlib only) |
| Source + config + seeds | `swap_run.py`, `seeds.txt` |
| Raw results | `results/heldout.jsonl` (JSONL rows) |
| Compute accounting | per-row `ops`, `cpu_s`, `wall_s` |
| Statistical analysis | bootstrap CI + p (in scorer) |
| Failure records | `FAILURE_AND_LIMITATIONS.md` |
| Artifact hashes | preregistration + sha256sum |

## Offline verifier

`swap_score.py` is the offline verifier for Experiment 1: it imports no CAIN code, reads raw rows,
and independently recomputes every contrast. Extending this pattern to the other experiments is the
plan (each gets a stdlib-only scorer).

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

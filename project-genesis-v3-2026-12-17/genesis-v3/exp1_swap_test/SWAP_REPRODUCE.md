# SWAP TEST — REPRODUCTION (17 Dec 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Frozen artifacts (hashes)

| Artifact | Path | sha256 |
|---|---|---|
| Inventor | `genesis-infinity-review-20261217/repo/inf1/inventor.py` | `0a5a3a5fcaddee6d9d51559868ce5054313d17152cd5f89b3adc040bc3aad387` |
| Held-out tasks | `genesis-infinity-review-20261217/repo/inf1/heldout_tasks.py` | `2faf061e036b5ceb8a3fe77be715ec50d70cefca70a8767df61419bfb70bfc97` |
| Prior P1 | `project-genesis-recursive-improver-20261217/inf1/results/lineage.json` G1.prior | `d2efc6a4af9eb7369f546e476103580694cc38119976dcfe73150ee964f84452` |
| Modules | `project-genesis-recursive-improver-20261217/rerun/` | pinned by `DEPENDENCY_HASHES.txt` |

## Run (resumable; skips cells already present)

```bash
RERUN=/root/cain-work/project-genesis-recursive-improver-20261217/rerun
LINEAGE=/root/cain-work/project-genesis-recursive-improver-20261217/inf1/results/lineage.json
python3 -I swap_run.py "$RERUN" "$LINEAGE" seeds.txt out.jsonl 60000 12
```

## Score (stdlib-only, imports no CAIN code)

```bash
python3 -I swap_score.py out.jsonl seeds.txt > results.json
```

## Independent reconstruction (what was verified)

- Grid completeness: 960 cells, no duplicate / missing (arm × seed × task).
- Per-task arm solve rates recomputed from raw rows; SHUFFLE≡I1 confirmed cell-by-cell.
- The single-task decomposition (h12 drives the whole I1−I0 difference) recomputed independently.

## Expected outcome

The reported D1/D2/D3/E, per-arm, and per-task tables in `SWAP_FINAL_RESULTS.md` reproduce exactly
from `swap_score.py` over `results/heldout.jsonl`.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

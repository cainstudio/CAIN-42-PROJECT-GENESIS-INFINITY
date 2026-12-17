# SELFMOD-1 — EXECUTION BLOCKER (17 Dec 2026)

**Status:** `BLOCKED · evaluation crashed before producing results · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## What happened

The eight-arm confirmatory evaluation was launched (PID 84157, isolated dir `selfmod-run-20261217/`). Arm construction and the self-modification round completed and froze successfully:

- `equiv.log`: `cells=24 mismatches=0` (G0 re-encoding equals the INF-1 inventor — passed).
- `arms_meta.json.freeze.json`: HAND and BEST_STATIC strategies frozen with hashes; 13 dev tasks registered; BEST_STATIC meta ops recorded.

Then the evaluation **crashed** before writing any `heldout.jsonl`:

```
File "run_selfmod.py", line 130, in main
    task_ids = list(getattr(mod, a.ids_attr))
AttributeError: module 'seltmod_heldout' has no attribute 'IDS'
```

## Root cause (precise)

The runner registers the sealed held-out module by path and reads two attributes:
- `--specs-attr SPECS` → `getattr(mod, "SPECS")` — **succeeds**; the runner registered the task SPECS into `TASKS_BY_ID` (lines 128–129 ran without error).
- `--ids-attr IDS` (default) → `getattr(mod, "IDS")` — **fails**: the sealed module exposes `SPECS` (a list of spec dicts) but has no flat `IDS` attribute.

The runner was launched **without** `--ids-attr`, so it defaulted to `IDS`, which the module does not define. This is the same class of runner/interface mismatch the earlier governance audit flagged: the runner and the sealed module were never reconciled on the task-id interface.

## Minimal fix (for the experiment owner, not applied here)

Derive the task id list from the SPECS that are already loaded:

```python
task_ids = [s["id"] for s in specs]   # instead of getattr(mod, a.ids_attr)
```

or launch with a correctly-populated `--ids-attr`. Any change to the runner changes its hash, so the runner must be re-frozen and re-committed before a re-run, and the re-run must be performed by the designated blind runner (session 46911a), not this development session.

## Why this session did not re-run

1. Re-running would import the sealed held-out module into this session, breaking the blind protocol (this app is explicitly flagged in the sealed commitment as a prior held-out reader).
2. The fix changes the runner hash, which is a governance decision for the experiment owner.
3. The operator's directive: "If execution cannot proceed, stop at the precise blocker and report it."

## Preserved evidence

- `selfmod-run-20261217/results/run.log` — full traceback + frozen-strategy record.
- `selfmod-run-20261217/equiv.log` — equivalence check pass.
- `selfmod-run-20261217/results/arms_meta.json.freeze.json` — frozen arms.

No `heldout.jsonl` exists; no eight-arm results exist. No result is claimed.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

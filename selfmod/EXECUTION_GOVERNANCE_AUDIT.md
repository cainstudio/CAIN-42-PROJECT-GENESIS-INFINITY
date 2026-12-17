# SELFMOD-1 — EXECUTION GOVERNANCE AUDIT

**17 December 2026 · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

This documents the execution-governance conflict that arose during SELFMOD-1 preparation and its
resolution. It preserves the historical record without altering frozen artifacts.

## 1. What happened

Two opencode sessions independently created preparation artifacts for SELFMOD-1, producing two
preregistrations and two runners:

| Artifact | Author | Disposition |
|---|---|---|
| `PREREGISTRATION.md` | session 46911a (experiment owner) | **CANONICAL** (frozen, tied to the seed/randomness commitment) |
| `SELFMOD1_PREREGISTRATION.md` | this session (a duplicate draft) | removed — redundant |
| `run_selmod1.py` | session 46911a | **CANONICAL** |
| `run_selfmod.py` | this session (a duplicate draft) | removed — redundant |

## 2. Reconciliation decision and justification

The owner's `PREREGISTRATION.md` is canonical because it is the version bound to the frozen seed
commitment (`FROZEN_RANDOMNESS.txt` = `c68a7d…1c62d`), records the **passed equivalence gate
(33/33 cells)**, and specifies the precise A1–A5 bootstrap thresholds. The duplicate draft used
different (non-committed) seed numbers and a different meta budget; it was never the freeze record.

The duplicate draft's material differences (recorded, not re-instated): confirmatory seeds hard-coded
640001–640020 (owner: derived from the randomness commitment), B_meta 20 000 (owner: 30 000),
accept margin 0.05 (owner: 1 task), and a looser Outcome A/B rule (owner: A1–A5 with 1/18 threshold).

**No held-out result was used to make this decision.** The owner's frozen version was already canonical
by its commitment and equivalence record; the duplicate was removed to avoid ambiguity.

## 3. MEMORY_ONLY limitation

The INF-1 lineage prior is reported **None** at freeze (see `MEMORY_ONLY_LIMITATION.md`). As a result
the MEMORY_ONLY arm is order-only and, absent a supplied lineage prior, is G0-equivalent. This is
disclosed, not manufactured around: no replacement prior was retrieved, and the arm is not removed.

## 4. Blind-protocol separation (see BLIND_PROTOCOL.md)

- **Development session** (may inspect public benchmark definitions; must not read the sealed held-out file).
- **Designated blind runner** (session 46911a): executes the frozen package against the sealed set by path; does not disclose answers.
- **Independent evaluator**: runs `scorer.py` (stdlib-only) on raw rows; reports discrepancies.
- **Experiment owner**: authorizes the canonical protocol.

This session is **not** the designated runner and must not execute against the sealed set.

## 5. Freeze + preflight

`CANONICAL_EXECUTION_MANIFEST.json` pins the 10 frozen artifact hashes and the 2 protected (sealed)
hashes. `preflight_verify.py` fails closed: any missing file, hash mismatch, missing arm, or wrong seed
count aborts execution. Current result: **PREFLIGHT PASS** (10 frozen + 2 protected verified).

## 6. Execution status and verdict

| Item | Status |
|---|---|
| Frozen package integrity | PASS (preflight) |
| Equivalence gate | PASS (33/33, owner's record) |
| Eight-arm evaluation | **RUNNING** (owner's `run_selmod1.py`; no results yet) |
| Independent scoring | pending raw rows |
| This session's execution authorization | **NONE** (not the designated runner) |

**Verdict: READY FOR AUTHORIZATION / EXECUTING (by the owner session).** The canonical package is frozen
and verified, but this session has no authorization to execute and must not compete against the sealed
held-out set. No result is claimed until the owner's run completes and `scorer.py` is run independently.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

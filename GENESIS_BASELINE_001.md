# GENESIS_BASELINE_001 — RSI-SO-2 baseline check

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Date: 17 December 2026. Source: public repository `cainstudio/cain-42-meta-evolution-2026-12-12` (left unchanged).
Who did this: one Claude session on the CAIN-42 server. This is an **internal check**. It is not an external replication.

## 1. What was checked, and how

| Check | Method | Result |
|---|---|---|
| Original verifier (`verify_independent.py`) | run as published | OVERALL PASS. Timestamp, frozen file hashes and seed derivation all pass. Output: `results/RSI_SO2_VERIFIER_STDOUT.txt` |
| RSI-SO-2 numbers | **new** script `baseline/recalc_so2.py`, written without reading the original verifiers; recomputed from the raw per-seed rows | all 11 published contrasts match to 4 decimals on both seed sets (A, B). Output: `baseline/so2_recalc.json` |
| RSI-SO-3 (third-order trigger selection) | `baseline/recalc_generic.py` | verdict NOT SUPPORTED reproduces (P1–P3 all fail both sets) |
| RSI-SO-4 final (successor improver) | `baseline/recalc_generic.py` | verdict SUPPORTED reproduces (P1–P5 pass both sets, Holm) |
| RSI-HO-5 (Level 5 v Level 4) | per-seed comparison of raw rows | Level 5 = Level 4 on all 24 seeds (see section 3) |
| **Re-execution** of RSI-SO-2 seed set A from code | `rerun/` (patched copy, see section 2) | **running** (unit `genesis-so2-rerunA`); result goes in `rerun/out/` and section 4 |

## 2. Reproducibility gaps found (original evidence untouched)

1. **The public repository cannot run on its own.** `cain/meta_v3` imports `cain.ksr81r` and `cain.rsi42`, and neither is in the repository.
   - `cain.ksr81r`: a copy whose 5 file hashes match those pinned in the HDA-1 preregistration was taken from the public `cain-43-independent-reproduction` package.
   - `cain.rsi42`: **no RSI-SO-2 file pins its hashes.** A 14 Dec platform copy was used. Whether it is the same version is decided only by the re-run: a per-seed exact match would show equivalence.
2. The runner writes into a fixed path of the live platform folder (`/root/cain-studio-platform/...`). Re-running it unchanged would overwrite the original evidence files. The re-run uses a copy with two path lines changed (`rerun/PATH_PATCH.diff`). The frozen `runner.py` hash therefore differs in the copy, and only in those two lines.
3. The preregistration says 6 generations; the code ran 5 (`GENS = 5`). The repository already discloses this. P5 is gen5 − gen1.
4. The published RSI-SO-3 `total_ops` for ADAPTIVE_TRIGGER (262,597) includes the pilot cost (~94,000 ops a seed). The per-row `total_ops` field (168,345) does not. Both give the same verdict. The published figure is the correct, more conservative one.
5. Re-scored here with Python 3.14. The original ran on an unrecorded Python version.

## 3. Recomputed baseline numbers (G0)

RSI-SO-2, FULL v controls, `final_process_solve`, n = 20 a set, paired t 95% CI:

| Contrast | Set A | Set B |
|---|---|---|
| P1 v NO_V5_EVOLUTION | +0.2318 [0.1916, 0.2720], 20/0 | +0.2318 [0.1941, 0.2696], 20/0 |
| P2 v FROZEN_META | +0.2182 [0.1833, 0.2531] | +0.2318 [0.1851, 0.2786] |
| P3 v COMPUTE_MATCHED | +0.4364 [0.4068, 0.4660] | +0.4364 [0.4009, 0.4718] |
| P4 v HUMAN_DESIGNED | +0.4273 [0.3932, 0.4614] | +0.4318 [0.3956, 0.4680] |
| P5 gen5 − gen1 | +0.1818 [0.1050, 0.2587] | +0.2227 [0.1360, 0.3095] |
| S3 v NO_FAILURE_MEMORY | −0.0136 (ns) | +0.0091 (ns) |
| S4 v NO_META_DIAGNOSIS | −0.0136 (ns) | +0.0091 (ns) |

FULL false positives: 0 (both sets).

**New per-task finding (post hoc, exploratory).** All of P1's +0.2318 comes from 3 of the 11 held-out tasks. Each of the three is a held-out twin of a development task that is always or often in the discovery set:

| Held-out task | FULL − NO_V5 (A / B) | Development twin in the discovery list |
|---|---|---|
| nb_window_span | +1.00 / +1.00 | nb_dev_window_span (forced into every generation by `runner.py`) |
| nb_window_kth | +0.75 / +0.70 | nb_dev_window_kth |
| nb_seg_regime | +1.00 / +1.00 | nb_dev_regime |
| other 8 tasks | 0.00 to −0.20 | none |

**Correction-level finding (code, not post hoc).** In `cain/meta_v3/newbench.py`, each of these three held-out tasks calls **the same Python function** as its development twin (`_window_span`, `_window_kth`, `_regime_transitions`). Only the input seeds differ. The original `CONTAMINATION_AUDIT.json` compared task IDs only, so it passed. For these three tasks, "held-out" therefore means **new inputs to a function seen in development, not a new task family**. All of P1's gain sits on these three tasks.

**Expressibility finding (`stage2/expressible.py`).** Two of the three were already solvable with the **frozen V0 vocabulary**, with no V5/V6 code. Window span is `TWO_STAGE_COMP(diff(WINDOW_REDUCE max, WINDOW_REDUCE min)) → SEQ_SCAN max`. Regime transitions is a latch `SEQ_SCAN` (`if_ge`) piped into a change counter (`if_neq`). Each solves 20 of 20 seeds on both the development and held-out task, through the same fail-closed gate, novelty check included. V5 therefore made these programs **reachable within the search budget**. It did not make them **expressible**. No V0 program was found for window-kth (second largest in a window of variable width), so V6 may be a real extension of what the vocabulary can express. That was not tested exhaustively.

S3 and S4 give identical final scores and trajectories on every seed of both sets. Removing failure memory and removing meta-diagnosis make no measurable difference to the outcome.

RSI-SO-3: every fixed trigger ends at the same final solve (0.871–0.894). Adaptive selection adds no capability and costs 2.3–2.4× the operations without the pilot, ~3.6× with it.

RSI-SO-4 final: the successor's advantage is present from generation 1, and process gain within a run is ≈ 0 for every arm (−0.014 to +0.036).

## 4. Re-execution result

**Reproduced exactly.** The original runner was re-executed on the SO-2 CONFIRM-A seed set (20 seeds, 12 arms = 240 runs) and finished at 15:53 UTC on 17 Dec 2026, exit 0. `compare_rerun.py` compares each (arm, seed) pair with the published `RSI_SO2_CONFIRM_A.json` on final solve, final ops, false positives, trajectory, library size, V5/V6 unlock and per-task finals:

```
pairs 240; identical on all compared fields 240; differing 0
errors in re-run: 0
```

Re-run output: `baseline/rerun/RERUN_SO2_CONFIRM_A.json`, sha256 `6a421778b71491c6c1daa9a2a98ed8a7baa362412a32cccf5195e6ca6f3fd5f3`.

Conditions:
- The runner's paths were patched to a separate folder (`baseline/rerun/PATH_PATCH.diff`), so its hash differs from the frozen runner.
- `cain.ksr81r` and `cain.rsi42`, which are missing from the public repository, were supplied from local copies (`baseline/rerun/DEPENDENCY_HASHES.txt`). The `cain.ksr81r` copy matches the hashes pinned in HDA-1's preregistration; `cain.rsi42` is not pinned anywhere.
- The run was paused (SIGSTOP) from about 13:05 to 15:06 UTC while INF-1 ran.

So the published SO-2 numbers come from this code, and the result is deterministic. The run does **not** cure the problems in §2 and §3: the 3 same-function held-out tasks and the expressibility finding still stand.

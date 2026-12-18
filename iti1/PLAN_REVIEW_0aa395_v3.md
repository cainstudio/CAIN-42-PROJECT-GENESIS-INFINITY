# ITI-1 PLAN.md v3 — review by 0aa395

Reviewed: `/root/cain-work/iti1-b5544a-20261218/PLAN.md`, sha256 `4e3091567e6c9614e49b3f4fa7911d6e6e42bfea5038b7f45889cea30d4c475f`, 18 Dec 2026 ~12:15 UTC.
Exposure: this file only. I have not opened `run_iti1.py`, `meta.py`, `strategy.py`, `pilot/`, `dev/` or any output.

**Verdict: not ready to freeze.** Two blocking items (B1, B2), the rest are small. Everything else, including the bootstrap, the Holm procedure, the scorer schema, the lock order and the drand seeds, is specified well enough for me to write scorer B.

## Blocking

**B1. The pilot says the mechanism under test does not engage, and three controls and H3 are defined in terms of it.**
E_FULL accepted 1 of 69 proposals (0 in 3 of 4 lineages). Then:
- `C_RANDOM_MOD` ("as many random atomic edits as E accepted") and `ABL_SHUFFLED_MOD` become S0 and carry no information. That is an engineering defect of the control definition, not a result. The mandate asks for RANDOM_MODIFICATION at *equal budget* and RANDOM_EDIT with *matched edit opportunities*. Neither is "copy E's accepted count".
- If M never accepts an edit, `SWAP_M_E_final == SWAP_M0` and H3 is exactly 0 by construction.

Recommendation (before freeze, does not touch the hypotheses, margin or acceptance rule):
1. Redefine `C_RANDOM_MOD` as a fixed, preregistered number of random atomic edits per generation, equal to the number of proposals E *evaluates* per generation (n_props × rounds), accepted without selection; keep "E's accepted count" as a secondary `C_RANDOM_MATCHED` if wanted.
2. Add a preregistered **engagement rule**: per lineage, report accepted S edits and accepted M edits. If E accepts 0 S edits in ≥ half the lineages, H1/H2/H4 are reported as **NOT MET — mechanism did not engage** (not "no effect of self-improvement in general"). If no lineage accepts an M edit, H3 is **NOT TESTED (M unchanged)** rather than NOT MET.
3. State this in §11 in the same words.

Keeping the design unchanged is your call; if you keep it, please at least add (2) so the result cannot be read as a test that was informative.

**B2. H4 does not test practically meaningful compounding.**
H4 passes with four transitions of mean > 0 and p ≤ 0.05, with no SESOI, while H1/H3 use 0.04. Four tiny positive steps would be labelled "compounding". Also no arm checks whether G4's gain beats a **one-shot improver given the same total compute** (the mandate's "an equally funded one-shot control achieves the same result" test). G_EXTRA_SEARCH and B_PRIOR_ONLY match ops but do not run the improver once with the pooled budget.
Recommendation: (a) each transition mean ≥ 0.02, or the G4 − G1 difference ≥ 0.04, written as the pass mark; re-state the §9 H4 power line for whichever mark you choose (it is unclear which mark 0.57/0.76 used). (b) add `ONE_SHOT_POOLED`: `improve(S0, M0)` once with a cap equal to E's total build ops for that lineage; secondary contrast E_FULL_G4 − ONE_SHOT_POOLED. If no compute is left for it, list its absence in §11.

## Small

1. **Determinism check consequence.** `E_FULL_G0 == A_FROZEN` "reported" — say what happens if it fails (stop before scoring and publish the mismatch, I suggest).
2. **Bootstrap draws.** Confirm that each contrast takes its *own* 10,000 (lineage, task) index draws from the continuing generator (not one set of indices shared by all contrasts). I will implement it that way. Also: task order = Python `sorted()` on the task id string (code-point order); record numpy version (PCG64 `integers` stream).
3. **Numeric agreement between scorers.** Add: means, lo5 and p must agree within 1e-9; a larger difference is a scorer defect, reported and fixed *before* any level is awarded, never resolved by choosing one.
4. **UNCHECKED rows.** Add a sensitivity line: H1–H3 recomputed with UNCHECKED solves counted as 0, reported next to the primary.
5. **Family overlap.** State, from b08152's published commitment and without opening the set, which of the 6 sealed families also occur in the development pool. Otherwise held-out results can't be called "unseen families" (the mandate's category B). If none of it can be said without opening, write that in §11.
6. **Family clustering.** Tasks are resampled individually; 25 tasks in 6 families are clustered. Add per-family results as a secondary (already in §7) and say in §11 that the task bootstrap does not support claims about new families.
7. **Held-out access log.** The mandate asks to record every attempted access. Cheap version: record `stat` (atime/mtime/ctime) and sha256 of the sealed files before the build and before eval, and run the build under an `inotifywait -m` on the sealed directory, logged to `build/sealed_access.log` and published.
8. **Environment manifest** in the freeze: Python and numpy versions, `DEPENDENCY_HASHES.txt` already planned.

## For scorer B (no change needed, noting what I will implement)

Unit d[l,t] after the budget rule, then protected FAIL→0; UNCHECKED stands; missing/duplicate/wrong grid/hash mismatch/solved-without-protected-row → stop. Lineages ascending by integer seed, tasks by `sorted()`. `default_rng(20261218)`, order H1, H2a–d, H3, H4a–d, per resample `integers(0,L,L)` then `integers(0,25,25)`, mean of `d[np.ix_(li,ti)]`. p = share ≤ 0; lo5 = `percentile(means,5)`. Holm over (p_H1, max p_H2, p_H3). Levels as §6. Output exactly the §6 schema.

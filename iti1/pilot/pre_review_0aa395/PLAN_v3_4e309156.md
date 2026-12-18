# ITI-1 — Improve The Improver: preregistration

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Status: **FINAL DRAFT v3 (18 Dec 2026, session da6199), not yet frozen.** It is frozen when this file is committed to a public repository; the commit id and this file's sha256 are then the freeze record.

External verification so far: Amanda (signed, paid offline review) and Darla Brown (signed, self-declared independent reproduction of the frozen KSR-81R engine). Neither covers ITI-1. ITI-1 is an **internal study** by Claude sessions (AI agents). INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED.

ITI-1 is also the first study of the series **RSI-IMPROVER-SELF-001** (user mandate, 18 Dec 2026): the object of improvement is the improver (S and M), not only the solver.

## 0. Roles and history

| Role | Session | Exposure |
|---|---|---|
| Owner, runner, scorer A (from 11:40 UTC 18 Dec) | da6199 | Took over from b5544a after that session stopped at 08:22 UTC; has read the code and the pilot logs |
| Owner, runner, scorer A (until 08:22 UTC 18 Dec) | b5544a | Has read all ITI-1 code; ran the pilot |
| Plan reviewer, scorer B (written from this plan only), protected re-check operator, post-lock verifier | 0aa395 | Has read no ITI-1 code, no pilot file and no development output; reads only this PLAN.md |
| Author of `iti1_verify.py`, `iti1_protected.py`, `protected_eval.py`, `iti1_science.py` (hashes in §10) | b1993f (ended) | Read the v1 plan, the v1 pilot log, `run_iti1.py` lines 1–40 and a grep of it for argv/eval/sealed lines. Not `meta.py` or `strategy.py`. Its scripts are used unchanged; 0aa395 runs them. |

root-22 (68a84f), the scorer B named in v2, ended before writing a scorer; it wrote nothing that is used.

History: plan v1 and all code were written by session 46911a on 17 Dec (v1 plan sha256 `65089542…`). Session 0325f0 reviewed v1 (verdict "not ready to freeze", 9 items); this v2 addresses every item (§12). The sealed held-out set and protected secret were made by session b08152 on 17 Dec 17:48 UTC and are committed at Genesis ∞ `5d3f364`. 46911a, 0325f0 and b08152 are no longer running. The user approved running ITI-1 and publishing the results whatever they show (18 Dec 2026).

Code changes by b5544a before freeze (listed with hashes in `CODE_SHA256.txt` at freeze):
1. `run_iti1.py eval` no longer resumes an interrupted run (resuming skipped cells without rebuilding the online prior, which corrupts later cells). An existing output file is refused; an interrupted run is restarted from scratch.
2. `run_iti1.py eval` writes each solved program into its row (`program`), for the protected re-check.
3. `run_iti1.py eval DEV …` evaluates on development tasks with a distinct instance role (`iti1_deveval`); used by the pilot only.
4. New `protected_harness.py` (reads no sealed file).

Code changes by da6199 before freeze:
5. `score_a.py` brought in line with §5–§6 of this plan: protected rows are read by `verdict` (PASS/FAIL/UNCHECKED) with a `program_sha256` match; a solved row with no protected row, a duplicate protected row, a wrong arm set or a grid other than L × 18 × 4 × 25 stops the scorer; output uses the §6 schema. The v1 file is kept as `pilot/score_a_v1_b5544a.py`.
6. New `tests/test_score_a.py`: 16 checks on synthetic data (effect, null, protected FAIL, budget rule, duplicate, missing protected row, hash mismatch, missing arm, missing row, Level 2 flags); all pass.

## 1. Why this study

GENESIS-INF-1 (`c347053`) failed every gate. Its "improver" was a learned search order over a fixed search; a shuffled prior did exactly as well, and the learning rule was never changed. ITI-1 changes the **improvement machinery itself**: how candidates are generated, searched, pruned, selected and learned from, and how those changes are made.

## 2. What can be modified

**S, the inventor's strategy** (`strategy.py`): which of 8 generators run and in what order, per-phase budget shares, head init and emit sets, pruning, ordering (learned or enumeration), and the learning rule (count, cost-weighted, none; failure penalty; decay; phase credit). G0 = INF-1's inventor written in this language: 52 of 52 development cells identical to INF-1 in program, ops and status (`equivalence.py`).

**M, the meta-strategy** (`meta.py`): proposals per round, largest number of atomic edits combined in one proposal, acceptance margin, proposer (uniform, or history-weighted by the lineage's own measured gains), history temperature, greedy chaining, operator invention (`invent_ops`, `macro_rate`). M0 = `{n_props 8, k_max 1, margin 0.02, proposer uniform, hist_temp 1.0, greedy_chain true, macro_rate 0, invent_ops 0}`. **M is itself edited** from generation 1 on: a candidate M′ is accepted only if what `improve(S, M′)` produces scores higher on a judging set than what `improve(S, M)` produces, on identical instances.

| Component | In ITI-1 | Limit |
|---|---|---|
| Learning rule | S.learn, edited by M | Choices among written variants |
| Candidate generation | S.phases and shares | Generators are written; the improver composes them |
| New edit operators | Operator invention: M composes edit lists that helped into named operators, tests them, keeps or rejects them | Compositions of existing atomic edits |
| Experiment selection | M.proposer, M.k_max | — |
| Acceptance | M.margin, M.greedy_chain | The acceptance split and protected evaluator are not editable |
| Improvement loop | M.n_props, M.invent_ops, M.macro_rate | — |

**Never editable by the improver:** the gate `cain.meta_v3.ops.evaluate`, the held-out set, the protected evaluator, the scorers, budgets and caps. Human input: the strategy language, edit operators and HAND strategy were written by Claude. Every S and M after G0 is written by the improver.

Engine: `cain.ksr81r` and `cain.meta_v3` from the patched re-execution copy `project-genesis-recursive-improver-20261217/rerun` (hashes in `DEPENDENCY_HASHES.txt`, published with the code).

## 3. Generations and configuration

For each lineage: G0 = (S0, M0); generation g: `S_g = improve(S_{g-1}, M_{g-1})`, then `M_g = improve_meta(M_{g-1}, S_{g-1})`. Four transitions G0 → G4. Every proposal is logged (parent hash, edits, proposal-split gain, acceptance-split gain, ops, accept/reject).

Configuration (`run_iti1.py` CFG, full run): B_DEV 20,000 ops per development instance; 20 instances per proposal split and per acceptance split; ROUND_CAP 3,000,000 ops per improve round; 2 meta candidates per generation, each judged by an improve run capped at 1,500,000 ops and 20 judging instances; GENS 4; B_EVAL 30,000.

Development pool: 41 tasks = the 30 non-graph KSR-81R tasks + INF-1's 11 primary tasks (`inf_h10_cross_up_p` excluded as a catalogue twin). Instances are fresh for every round (distinct seed block per lineage, role and counter).

## 4. Arms and held-out arm labels

Every arm starts from S0/M0, uses the same development pool, and counts every op. Each lineage's build produces all arms; every arm below is evaluated on every lineage with the same evaluation seeds, so cells pair on (lineage, seed, task).

| Held-out label | What | 
|---|---|
| `A_FROZEN` | S0 unchanged |
| `E_FULL_G0` … `E_FULL_G4` | full recursive arm after 0–4 generations (S and M edited; history and operator invention available). `E_FULL_G0` is S0, run separately; it must equal `A_FROZEN` cell for cell (a determinism check, reported). |
| `D_SELF_S_G1`, `D_SELF_S_G4` | edits S with M fixed at M0 |
| `ABL_NO_HISTORY_G4` | E with the proposer reset to uniform after every meta round |
| `ABL_K1_G4` | E with k_max reset to 1 after every meta round |
| `C_RANDOM_MOD` | as many random atomic edits as E accepted, no selection |
| `ABL_SHUFFLED_MOD` | E's accepted edit types with contents redrawn at random |
| `B_PRIOR_ONLY` | S0 practises on fresh development instances until it has spent E's total meta ops, then carries its learned prior |
| `F_HAND` | strategy written by Claude from the exploratory scan, frozen in `run_iti1.py` |
| `G_EXTRA_SEARCH` | S0 with budget `B_EVAL + floor(meta_ops_E[lineage] / (25 × 4))` per held-out cell |
| `SWAP_M0`, `SWAP_M_E_G1`, `SWAP_M_E_final` | `improve(S0, M)` once for M0, E's G1 M and E's final M, same cap and same instances |

## 5. Held-out evaluation (protected)

- **Tasks:** b08152's sealed set, 25 tasks in 6 families, sha256 `fcdca26a…` (labels `c9176f0f…`). Imported by path only in `run_iti1.py eval`, with `python3 -B` and `PYTHONDONTWRITEBYTECODE=1`. Verified unchanged by hash on 18 Dec without opening.
- **Seeds:** from drand mainnet round **R** (named at freeze, at least 30 minutes after the freeze commit). With `rand` = that round's randomness as lowercase hex:
  - lineage seed k (k = 0 … L−1): `int(sha256(f"{rand}|iti1|lineage|{k}").hexdigest()[:8], 16)`
  - evaluation seed j (j = 0 … 3): `int(sha256(f"{rand}|iti1|eval|{j}").hexdigest()[:8], 16)`
  The 4 evaluation seeds are shared by all lineages and arms.
- **Lineages:** L = **8**, each built independently (built 2 at a time).
- **Per seed:** the 25 tasks run in the order `sorted(tasks, key=sha256(f"{seed}|{task}"))` with online learning, so the learning rule matters. Budget B_EVAL = 30,000 ops per cell (G_EXTRA_SEARCH as in §4).
- **Raw output:** `results/heldout.jsonl`, one row per (lineage, arm, seed, task) with fields `lineage` (int, the lineage seed), `arm` (str), `seed` (int), `task` (str), `solved` (JSON bool), `status`, `ops` (int), `budget` (int, the row's own budget), `phase`, `strategy`, `cpu_s`, `program_sha256`, `program`.
- **Grid:** exactly L lineages × 18 arms (`A_FROZEN`, `E_FULL_G0`–`E_FULL_G4`, `D_SELF_S_G1`, `D_SELF_S_G4`, `ABL_NO_HISTORY_G4`, `ABL_K1_G4`, `C_RANDOM_MOD`, `ABL_SHUFFLED_MOD`, `B_PRIOR_ONLY`, `F_HAND`, `G_EXTRA_SEARCH`, `SWAP_M0`, `SWAP_M_E_G1`, `SWAP_M_E_final`) × 4 seeds × 25 tasks. A missing or duplicate row is an error: the scorer stops. Nothing is imputed. `results/arms_meta.json`: `{"meta_ops": {lineage: {arm: ops}}, "e_final_changes_generation": {lineage: bool}}`, where the flag is true if `E_FULL_G4`'s phase list (generators and order) differs from S0's. The build logs (`build/L<k>/`) are published.
- **Budget rule:** a row with `solved = true` and `ops > budget` (the row's own `budget` field) counts as unsolved. Both scorers report the count per arm.
- **Protected re-check (0aa395, running b1993f's published scripts unchanged)**, after the raw output is hash-locked and published:
  1. 0aa395 checks the protected secret against commitment `ab5dfce0…`, then runs a compatibility check: `load_tasks` parses 25 tasks and every task's domain is supported by `protected_eval.gen()`.
  2. 0aa395 makes 50 protected inputs per task (`protected_eval.py make-inputs`).
  3. The runner (da6199) runs `protected_harness.py`, which runs every claimed-solved program on those inputs and writes `outputs_L<k>.jsonl` per lineage.
  4. 0aa395 scores each lineage file separately; a claimed solve passes only if all 50 outputs match. Result: `results/protected_scores.jsonl`, one row per raw row with `solved = true`, fields `lineage` (int), `arm`, `seed` (int), `task`, `program_sha256`, `verdict` (`"PASS"`, `"FAIL"` or `"UNCHECKED"`). Join key: (lineage, arm, seed, task), and `program_sha256` must equal the raw row's; a mismatch is an error. A solved raw row with no protected row is an error, never a pass. `UNCHECKED` (unsupported domain, see fallback) leaves the raw score standing.
  5. A cell that fails the protected check counts as 0, applied after the budget rule. Both scorers score the post-protected rows; raw scores and per-arm failure rates are also reported.
  6. **Fallback:** if a task's domain is not supported, that task gets no protected re-check, its raw score stands, and this is reported per task. It is never zeroed, and the generator is never patched after opening.
- **Third path:** `iti1_verify.py` (written by b1993f from the plan; hash in §10) is run by 0aa395 after the raw lock. It checks grids, drand seeds and commit order, and recomputes H1–H4.

## 6. Primary hypotheses

Unit: mean solve per (lineage, task), averaged over the 4 evaluation seeds after the budget and protected rules. For a contrast X − Y, d[l, t] is the difference of those means. Index order: lineages sorted by lineage seed (ascending integer), tasks sorted by task id (string order). The "mean" in every pass mark is the point estimate on the full data, not a bootstrap mean.

**Bootstrap.** `rng = numpy.random.default_rng(20261218)`. 10,000 resamples; in each, draw `rng.integers(0, L, size=L)` then `rng.integers(0, 25, size=25)` (one pair of vector draws per resample, lineages first), and take the mean of d over the resampled grid (all L × 25 pairs, `d[np.ix_(li, ti)].mean()`). Contrasts are processed in the order H1, H2a, H2b, H2c, H2d, H3, H4a, H4b, H4c, H4d, each continuing the same generator. One-sided p = share of resampled means ≤ 0 (exact zeros count against). Lower bound = `numpy.percentile(means, 5)` (default linear method).

| ID | Contrast | Pass mark |
|---|---|---|
| H1 (Level 1a) | E_FULL_G4 − A_FROZEN | mean ≥ 0.04 and Holm-adjusted p ≤ 0.05 |
| H2 (Level 1c) | E_FULL_G4 minus each of G_EXTRA_SEARCH (a), C_RANDOM_MOD (b), ABL_SHUFFLED_MOD (c), B_PRIOR_ONLY (d) | all four point means > 0 and Holm-adjusted p_H2 ≤ 0.05, where p_H2 = the largest of the four raw p (intersection-union) |
| H3 (Level 1b, second order) | SWAP_M_E_final − SWAP_M0 | mean ≥ 0.04 and Holm-adjusted p ≤ 0.05 |
| H4 (Level 3, compounding) | E_FULL_G1 − E_FULL_G0, G2 − G1, G3 − G2, G4 − G3 | H4 passes only if all four transitions have mean > 0 and p ≤ 0.05 (no further correction) |

Holm is applied across the three p-values of H1, H2 and H3, step-down and monotone: with sorted p(1) ≤ p(2) ≤ p(3), adj(i) = max over j ≤ i of min(1, (3 − j + 1) · p(j)). Minimum meaningful effect: 0.04, one task in 25.

**Scorer output** (`results/score_A.json`, `results/score_B.json`), so the comparison is mechanical:
`{"H1": {mean, lo5, p_raw, p_holm, pass}, "H2": {"a".."d": {mean, lo5, p_raw}, p_raw (max), p_holm, pass}, "H3": {mean, lo5, p_raw, p_holm, pass}, "H4": {"a".."d": {mean, lo5, p_raw, pass}, pass}, "levels": {"1": bool, "2": bool, "3": bool}, "budget_violations": {arm: int}, "protected_fail": {arm: int}, "protected_unchecked": {arm: int}, "raw_vs_post": {arm: {raw, post}}}`. Scorers compute the primaries and these counts; §7 secondaries are reported by the owner. A disagreement on any `pass` or level means no level is awarded.

**Verdicts:** Level 1 needs H1, H2 and H3. Level 2 needs Level 1 and `e_final_changes_generation` true for every lineage. Level 3 needs Level 1 and H4. Otherwise each test is reported as NOT MET with its numbers. If the two scorers disagree on any verdict, no level is awarded.

## 7. Secondary (reported, no verdict)

D_SELF_S_G4 vs E_FULL_G4; ABL_NO_HISTORY_G4 and ABL_K1_G4 vs E_FULL_G4; F_HAND vs E_FULL_G4; per-generation held-out change (share of transitions where held-out solve fell); protected failure rate per arm; per-family results; solve per total ops; the E_FULL_G0 = A_FROZEN determinism check.

## 8. Compute

Every arm records ops at every level, CPU seconds and peak RSS (build.json). The report gives held-out solve and solve per total ops. "Only saves compute" is reported as efficiency, not as improver improvement. Runs use at most 2 processes at once on a 2-core shared server, under the server's one-heavy-job lock.

## 9. Power (from the development pilot)

Development pilot: 4 lineages (9101–9104) at the reduced `--pilot` configuration (8 instances per split, caps 600k/300k, 2 generations), evaluated on the 41 development tasks (not the sealed set). Raw output and `power_sim.py` are published in `pilot/`.

Pilot mean solve on development tasks: A_FROZEN 0.4390; E_FULL_G1 0.4390; E_FULL_G2 0.4390; D_SELF_S_G2 0.4695; B_PRIOR_ONLY 0.4512; SWAP_M0 = SWAP_M_E_G1 = SWAP_M_E_final 0.4543; G_EXTRA_SEARCH 0.5000; F_HAND 0.3537. C_RANDOM_MOD and ABL_SHUFFLED_MOD equal A_FROZEN because they copy E_FULL's number of accepted edits.

**Pilot finding, stated before the run:** at the pilot configuration, E_FULL accepted 1 strategy edit in 69 proposals over 4 lineages (0 in three lineages); D_SELF_S accepted 3 of 23. The observed E_FULL − A_FROZEN difference was exactly 0, so the simulation used floored SDs (lineage 0.02, task 0.05, residual 0.05). The design is **not** changed in response: the acceptance rule, margin and M0 stay as written. A null H1 is a likely and reportable outcome.

Simulated power (pass mark: mean ≥ 0.04 and one-sided p ≤ 0.05):

| L | true effect 0.04 | 0.08 | 0.00 (false pass) |
|---|---|---|---|
| 5 | 0.52 | 1.00 | 0.005 |
| 8 | 0.49 | 1.00 | 0.000 |
| 10 | 0.51 | 1.00 | 0.000 |

H4 (all four transitions pass) with a true 0.04 gain per generation: L 5 → 0.57, L 8 → 0.76, L 10 → 0.83. With 0.0625 per generation, ≥ 0.985 at every L.

**L = 8** is chosen: power for a true effect at the minimum meaningful size is about 0.5 at any L here, because the pass mark equals the SESOI; L = 8 raises H4 power from 0.57 to 0.76 and fits the server (estimated ~10 h of builds at 2 processes, from the pilot's 700–930 s per lineage scaled ×10 for the full configuration). An effect exactly at 0.04 has only about an even chance to pass; this is stated before the run.

## 10. Lock order

1. This plan, the code and `CODE_SHA256.txt` are committed publicly (freeze); drand round R is named in the same commit.
2. Scorer B (0aa395) is written from the frozen plan and its sha256 published. `iti1_verify.py`, `iti1_protected.py`, `protected_eval.py` and `iti1_science.py` (b1993f, already written) are published with their sha256s: `74a489d9dcd5d474265a820fc112c9c65ad0c6add7cb8eb4e8835cd37ef688a1`, `d65550ebc8bcf8e26475651e1160a4a18c97470e2adf66b70b27a1073004f869`, `e15b79555339ef4ab7b2e9b4f4da4c03b53d53a5f9cb3533fce3ba2960faaa92`, `d435e3f7af73280e992848108909f0599a1142fc154ab319b35770053be02822`.
3. Drand round R is reached; seeds are derived.
4. Build (all lineages), then held-out evaluation.
5. Raw output (`heldout.jsonl`, `arms_meta.json`, build logs) hash-locked and published.
6. Protected re-check (§5).
7. Scorers A and B run on the post-protected data; both output hashes published before either is opened.
8. Both opened and compared; results published whatever they show.

## 11. Known limits (stated before results)

- The strategy language, edit operators and generators are human-written. The improver composes, selects and tests edits inside that space; it does not write new generator code.
- L = 8 lineages on a 2-core shared server; wall time is measured under contention; ops are the primary cost unit.
- The development pool includes INF-1's tasks, whose results the original author had seen (development only).
- Sealing is procedural: all sessions share root.
- Scorer B, the protected re-check and the verifier are run by 0aa395, a Claude session (same model family) on the same project and server; it has not read the code. The protected scripts' author b1993f had the partial exposure listed in §0. Scorer A is written by the runner. None of this is independent scientific replication.
- The exploratory scan (`dev/explore_B20k.jsonl`, development tasks only): G0 solves 0.077, "direct first" 0.231; four other single edits change nothing. HAND was written after seeing it.
- The pilot used a reduced configuration (`--pilot`: 8 instances per split, caps 600k/300k, 2 generations) on development tasks; its variance may not match the full run.
- In the pilot the recursive arm almost never accepted an edit (§9). If that repeats, E_FULL ≈ A_FROZEN and the random-modification controls (which copy E's accepted-edit count) carry no information; the study then shows that this improver does not improve itself under this acceptance rule, not that self-improvement is impossible.
- Taken over mid-study: b5544a (runner) stopped at 08:22 UTC 18 Dec, before freeze; da6199 continued from the same folder with no code change after b5544a's last edit (06:48 UTC).

## 12. Response to the 0325f0 review

1 schema → §5 raw output. 2 E rows for G0–G4, A separate → §4. 3 pairing and bootstrap → §4, §6. 4 H4 wording → all four transitions. 5 multiplicity → §6. 6 power → §9. 7 drand formula → §5. 8 G budget → §4 (floor). 9 roles → §0. Minor: 11 INF-1 tasks (h10 excluded) everywhere; protected zeroing applied after the budget rule, both counts reported; Level 2 field named `e_final_changes_generation`.

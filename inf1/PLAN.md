# GENESIS-INF-1 — can the inventor learn to invent better, and does it carry over to new functions?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Status: **PLAN (frozen when this file's commit is pushed; seeds come from a drand round that is still in the future at freeze)**.
Series: CAIN-42-PROJECT-GENESIS-INFINITY. Predecessor: GENESIS_BASELINE_001 (RSI-SO-2 re-check, 17 Dec 2026).

## 1. Why this experiment

GENESIS_BASELINE_001 found that RSI-SO-2's "invention" unlocked hand-written program families, and that 2 of the 3 tasks behind its gain were already expressible in the frozen V0 vocabulary. A generic bottom-up inventor over that vocabulary (no family or task names) reaches some of them but costs 30k–100k operations, against ≤400 for the hand family; window-span was not reached in 3M. The hand families are therefore a **search prior**. The bottleneck this tests: **can the system learn that prior itself, from its own verified inventions, and does what it learns transfer to functions it has never seen?**

## 2. Generations (built by the system's own learning; the learning rule is fixed)

| Gen | Improver = inventor + prior | How it is produced |
|---|---|---|
| G0 | `inf1/inventor.py`, no prior (fixed enumeration order) | human-written (recorded as human input) |
| G1 | same inventor + prior P1 | G0 runs a learning round on the SO-2 discovery curriculum (13 non-graph tasks, seeds 610001–610005, 60,000 ops a task); P1 = feature counts of G0's verified inventions (`inventor.learn`) |
| G2 | same inventor + prior P2 | **G1** runs the next learning round (seeds 620001–620005, same budget); P2 = P1 + counts of G1's verified inventions |

What changes between generations is the learned **state** (the prior), produced by the predecessor's own search. The learning **rule** and the search space do not change. This test can support first-order and a limited second-order claim (the improvement machinery's state improves), and **cannot** support a third-order claim.

Human input (recorded): the inventor, its search space (the frozen V0 micro-IR plus one nesting rule), the feature definitions, the learning rule, the held-out functions, this plan. Written by a Claude session.

## 3. Tasks

- Curriculum (learning and improver test): SO-2 `DISCOVERY_IDS` without graph tasks (13).
- **Held-out:** 12 new functions in `inf1/heldout_tasks.py`, sha256 `2faf061e036b5ceb8a3fe77be715ec50d70cefca70a8767df61419bfb70bfc97`, written before any inventor ran on them. None is the same function as any curriculum task. Checked by function, not by id: `inf1/function_check.py` compares object identity and bytecode + constants of every held-out function against every curriculum function (output `inf1/FUNCTION_CHECK.txt`: NONE shared). Three curriculum tasks (nb_dev_*) are dev twins of SO-2 held-out tasks; SO-2's held-out set is **not** used here. Families: window (4), order (5), latch (3). Transfer label: near (3, share a building block with a curriculum task) or far (9). Results are also reported per family and per transfer label.
- **Catalog twin removed from the primary set:** session b08152's behaviour check (400/400 identical outputs) found `inf_h10_cross_up_p` is the same function as KSR-81R catalog task `seq_count_cross_k` (different text, so the bytecode check missed it). The file is not edited (its hash was already shared). **All primary and secondary tests use the other 11 tasks**; h10 is reported separately as a catalog twin. The other 11 have no code or behaviour twin among the 50 tasks in ksr81r/domains.py, newbench.py and newbench2.py (behaviour probe covers (int list, k) inputs only).
- Task instances: `domains.build_task_instance(task, seed, "inf1_heldout")` (5 train, 5 validation, adversarial, 8 test). "Solved" means the program passes the frozen fail-closed gate `cain.meta_v3.ops.evaluate`: train, then validation + adversarial, then the novelty check, then test. The invention budget includes those gate operations.

## 4. Arms on the held-out set (same budget B = 60,000 ops a task for every arm)

G0, G1, G2, SHUFFLED_G2 (P2's values permuted across its keys, seed 20261217: same prior size, wrong content), RANDOM_ORDER (random enumeration order, seeded per seed and task).

## 5. Seeds

Final seeds: 20 from drand default chain (`api.drand.sh`, chain hash 8990e7a9…b2ce) **round 6736165** (about 14:00 UTC, 17 Dec 2026), derived by `inf1/seeds.py`: SHA256("inf1" ‖ randomness ‖ uint32_be(i))[:4] mod 90000 + 700000, i = 0, 1, 2, …; a duplicate is skipped and i continues until there are 20 distinct seeds. Matched improver-test seeds: 630001–630010 (curriculum only, never held-out).

## 6. Raw output (input format for both scorers)

`results/heldout.jsonl`, one row per (arm, seed, task): `arm, seed, task, family, transfer, solved (bool), status, ops, cpu_s, wall_s, program_sha256`.
`results/improver.jsonl`, one row per (arm ∈ {G0, G1, G2}, seed, task): `arm, seed, task, solved, ops, cpu_s, wall_s`.
`results/lineage.json`: priors P1, P2 with sha256, learning ops, learning-round inventions.

## 7. Primary tests. Two separate families, never combined into one score

Per-seed scores: S_arm(seed) = mean over the 11 primary held-out tasks of `solved`. E_arm(seed, task) = log2(ops), ops capped at B.

**Intelligence family (Holm across I1, I2; one-sided α = 0.05)**
- **I1** G1 − G0: mean of S_G1 − S_G0 ≥ **1/11 (one task)** and the one-sided 95% lower bound > 0.
- **I2** G2 − SHUFFLED_G2: same rule. Tests whether the learned content matters, not just having a prior.

**Improver family (Holm across M1, M2; one-sided α = 0.05)** — "better at producing validated improvements"
- **M1** held-out invention cost: mean over seeds of the mean over tasks of E_G1 − E_G0 ≤ **−1** (half the operations per verified invention or attempt) and the one-sided 95% upper bound < 0.
- **M2** verified inventions per compute **on the held-out runs**: per seed, (inventions summed over the 11 primary tasks + 0.5) ÷ (ops summed over them) × 100,000, for G1 and G0 (the +0.5 is added to both counts on every seed, so a seed with 0 inventions is defined). Statistic: geometric mean of per-seed ratios G1/G0 = exp(mean per-seed log ratio) ≥ **1.5**. Bootstrap over seeds only (per-seed aggregates), 10,000 resamples, RNG seed 20261217; the one-sided 95% lower bound of the mean log ratio must be > 0. Verified inventions only: proposals count for nothing.
- *Secondary, labelled in-distribution:* the same M2 statistic on the matched curriculum runs (seeds 630001–630010). These are the functions P1 was learned from, so a gain there can come from replaying learned answers.

**p-values (both scorers compute them the same way):** from the bootstrap distribution of the statistic. I1/I2: p = (#bootstrap means ≤ 0 + 1)/(10,000 + 1). M1: p = (#bootstrap means ≥ 0 + 1)/(10,000 + 1). M2: p = (#bootstrap mean log ratios ≤ 0 + 1)/(10,000 + 1). Thresholds (1/11, −1, 1.5) apply to the point estimate. Holm uses these p.

**CI method (primary for I1, I2, M1):** two-way bootstrap, resampling seeds and tasks independently, 10,000 resamples, RNG seed 20261217, percentile bounds. M1 is also reported on cells solved by both arms only (secondary), so "faster" can be told apart from "reached more". Paired t over seeds is reported as secondary.

**Compute rule:** every held-out arm has the same per-task budget. Total held-out ops G1/G0 must be ≤ 1.5. The learning cost of producing G1 (G0's learning round) is reported, with break-even: the number of held-out tasks after which the savings repay it.

## 8. Verdicts

- **Intelligence improvement (Gate 1):** I1 passes after Holm.
- **Improver improvement (Gate 2):** M1 and M2 both pass after Holm. Meaning, and its limit: the learned prior makes **verified invention cheaper on new functions**. It does **not** show that G1 builds a better successor than G0 did; that is the G2 − G1 secondary below.
- **Dual (Gate 3) for G1:** Gates 1 and 2 both pass. If only one passes, G1 is reported as **single-axis**, not dual.
- **Second generation (secondary, reported, no gate):** the same metrics for G2 − G1 (I3, M3, M4). A **compounding** label needs G2 − G1 to pass the same thresholds; otherwise it is reported as a plateau or regression.
- **Secondary:** G1 − RANDOM_ORDER; cap rate (share of (seed, task) cells that ended at the budget) per arm; per family; near v far; CPU s, wall s and peak RSS per arm.
- **Scorer disagreement:** if scorers A and B disagree on any verdict, no gate is awarded until the cause is found and published; both outputs are published.
- No result is dropped. Failures are published.

## 9. Power (from development)

On the curriculum (seeds 600001/600002, not held-out), G1 solved the same 5 of 13 tasks as G0, so I1 may well fail: the prior reorders the search and may not extend reach within B. On the 4 tasks both solved, G1's operations were 9–27× fewer (log2 ratio about −3.5), so M1/M2 should have high power **if** the prior transfers. The held-out set was not used to estimate power.

## 10. Independent scoring and order of release

1. This plan is pushed to the public repo (commit = freeze) before round 6736165 exists.
2. Learning rounds, then held-out and improver runs, through `cain-heavy` (one job at a time, 600 MB cap). Expected time: ~1.5 h.
3. Scorer A (this session, `inf1/score.py`) and scorer B (session cbace5, written without reading scorer A) each lock a sha256 of their output. A is published first, then B; then both are opened.
4. The verdict stands only if both scorers agree. Standalone verifier and ledger by session b08152.
5. Results are published whatever they show.

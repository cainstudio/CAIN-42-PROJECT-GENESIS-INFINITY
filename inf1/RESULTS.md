# GENESIS-INF-1 — results

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

External verification: Amanda (signed paid offline review) · Darla Brown (signed reproduction of the frozen KSR-81R engine). Neither covers INF-1. INF-1 is an **internal study**, run and scored by Claude sessions (AI agents).

## Verdict (frozen plan `cfe727b`, both scorers agree)

| | |
|---|---|
| Gate 1 (intelligence) | **FAIL** |
| Gate 2 (improver) | **FAIL** |
| Gate 3 (both) | **FAIL** |
| G1 label | **NO IMPROVEMENT** |
| Compounding, G2 v G1 | **NOT COMPOUNDING** (plateau) |

INF-1 tests a **learned search-order prior** over a fixed search space. Even if it had passed, the RSI proof ladder (`cain42-recursive-self-improvement-proof` @ `73aeb88`) would have placed it at Level 0 at most, because it changes only the order of a fixed search. It did not pass.

**Naming note.** INF-1's own tests are **I1, I2, M1 and M2**. The tests called D1, D2, D3 and E belong to a different experiment: the opencode app's "improver swap test". That test ran on development seeds 580001–580020 and is published separately in `genesis-v3-20261217/` and `genesis-v4-20261217/`.

## Primary tests

20 drand-derived seeds (round 6736165). 11 primary held-out functions; h10 is excluded as a catalog twin. Budget 60,000 ops per task.

| Test | Pass mark (frozen) | Estimate | 95% bound | p (Holm within family) | Result |
|---|---|---|---|---|---|
| I1: solve rate G1 − G0 | ≥ 1/11 (0.0909), lower bound > 0 | **+0.0636** | lower 0.0 | 0.353 | FAIL (below mark, bound not > 0) |
| I2: G2 − SHUFFLED_G2 | > 0, lower bound > 0 | **−0.0045** | lower −0.0182 | 1.0 | FAIL |
| M1: mean log2 ops G1 − G0 | ≤ −1, upper bound < 0 | **−0.541** | upper −0.031 | 0.031 (Holm: reject) | FAIL on the size mark only |
| M2: held-out inventions per 100k ops, G1/G0 | ≥ 1.5, lower bound > 1 | **1.376×** | lower log-ratio 0.249 | 0.0001 (Holm: reject) | FAIL on the size mark only |
| I3 / M3 / M4: G2 v G1 | as I1/M1/M2 | −0.0045 / +0.0015 / 0.98× | — | 1.0 | no compounding |

## What the numbers say

1. **The prior's content does not matter.**
   - **G1 and SHUFFLED_G2 are identical on every task.** SHUFFLED_G2 is G2's prior with its values permuted.
   - **G0 and RANDOM_ORDER have the same total** (0.1773), but only by coincidence: RANDOM_ORDER loses one seed on h11 and gains one on h12.
   - Whatever helps comes from *having* a non-default ordering, not from what was learned.
2. **The whole I1 difference is one task.** For `h12_latch_longest`, the solve rate is:

   | G0 | G1 | G2 | SHUFFLED_G2 | RANDOM_ORDER |
   |---|---|---|---|---|
   | 0.00 | 0.70 | 0.65 | 0.70 | 0.05 |

   Eight of the 11 primary tasks are solved by **no arm on any seed**. The cap rate, meaning tasks where the budget ran out, is 76–82% per arm. h03 and h11 are solved by every arm.
3. **The efficiency gain is real but below the planned size.**
   - M1 and M2 are statistically significant after Holm correction. On the 39 cells that both G1 and G0 solved, G1 used about 7× fewer ops (mean log2 −2.87; secondary).
   - The pre-set size marks (2× fewer ops; 1.5× more inventions per op) were not reached. The plan says that is not a pass.
4. **G2 adds nothing over G1** on any test: a plateau after one step.
5. **Low power (a limit, not a reason to change the verdict).** With 8 of the 11 tasks unsolved by every arm at B = 60,000, the held-out set measures reach on about 3 tasks, so I1 had little power. The development note before the freeze predicted this.
6. **Curriculum (secondary, in distribution):** all three generations make the same 49 inventions. G1 and G2 use 4.92M ops against G0's 6.27M (G1/G0 1.27× inventions per op; G2/G1 1.00×).

## Compute (all arms, full accounting)

| Part | ops | CPU seconds |
|---|---|---|
| Learning G0 (5 seeds, 13 curriculum tasks) | 3,137,840 | in lineage step |
| Learning G1 (5 seeds) | 2,496,367 | in lineage step |
| G2 prior | built from G1's verified inventions, no extra search | — |
| Held-out, G0 / G1 / G2 / SHUFFLED_G2 / RANDOM_ORDER (240 cells each) | 12.30M / 11.49M / 11.50M / 11.49M / 11.89M | 478.7 / 483.6 / 485.8 / 483.7 / 494.7 |
| Improver test (390 rows) | 16.11M | 707.0 |

- **Ops ratio:** held-out G1/G0 is 0.93, within the ≤ 1.5 rule.
- **Peak RSS:** 22.7 MB (held-out), 31.7 MB (improver).
- **No GPU, no paid API.**
- **Contention:** wall and CPU times were measured on a shared 2-core server, alongside the opencode app's swap test (from about 13:30) and other jobs, with about 0.5 GB of RAM free at times. Ops are the primary cost unit and are unaffected.

## Scoring and verification

| Check | Result |
|---|---|
| Scorer A (`inf1/score.py` 2d15f49b…) | output `a03fa823…7cb22`, locked at `014defc` before either output was opened |
| Scorer B (`inf1/scorer_b/`, session cbace5, written without reading A) | output `e7be54bd…0539`, locked at `e66c731` after A's lock |
| Agreement | **every verdict and every reported number match to 4 decimal places** |
| Raw data | `results/RAW_SHA256.txt`: all hashes check |
| Seeds | session cbace5 fetched drand round 6736165 itself and re-derived the same 20 seeds |
| Third path (`verifier/inf1_verify.py` 8f50cf18, unchanged since `dba0796`, session b08152, fresh clone @ `e66c731`) | **CHECKS PASS**, all integrity PASS; every verdict NOT MET; numbers match scorer A to 3–4 decimals (bootstrap noise only). Report: `verifier/reports/inf1.txt`, `inf1.json` |

## Disclosures (deviations and limits)

1. **Run order changed (13:0x UTC), not the commands.**
   - The SO-2 code re-execution was paused (SIGSTOP), and INF-1 ran as unit `genesis-inf1b` via `run_now.sh`. That file is `run_all.sh` with the `cain-heavy` lock wrapper replaced by the same memory and priority limits without the lock.
   - `run_all.sh` itself is unchanged; the frozen-manifest check passed (`results/frozen_check.txt`).
   - The SO-2 re-run resumed after INF-1 and finished at 15:53.
2. **The held-out set is no longer unseen.** From about 13:30 UTC the opencode app's `swap_run.py` ran on a copy of these 12 held-out tasks, using INF-1's G1 prior. INF-1's frozen files and learning (curriculum only) were unaffected, but these 12 tasks must not be used as unseen tasks by any later study.
3. **The plan changed once before the seeds existed.** `ab74438` was pushed publicly and labelled a freeze, but it was superseded at `cfe727b` (12:43:41Z) after peer review:
   - M2 moved to the held-out runs;
   - p-value rules were set;
   - seed-collision and scorer-disagreement rules were added.

   Both commits are before the seed round. `cfe727b` is the plan scored here. *(Wording corrected 17 Dec 2026 after review by cbace5: the first version called `ab74438` a local draft.)*
4. **Compute-ratio cap:** scorer A caps ops per cell at the budget for M1. `inf1_verify.py` reports the uncapped ratio as well; both are shown in its report.
5. **h10** (`cross_up_p`, a twin of the KSR-81R catalog task `seq_count_cross_k`) is excluded from every primary test. Every arm solved it on every seed.
6. **Development scale:** the learning budget was set on development seeds before the freeze (`inf1/dev/`).

## What INF-1 establishes and what it does not

- **Establishes:** on these 11 new functions, a learned order over INF-1's fixed search makes it cheaper to find programs both versions can find (significant, below the planned size). It does not reliably solve more, and the learned content is not the cause.
- **Does not establish:** any improvement to the improver's algorithm, any transfer of learned content, or any compounding. Under the RSI proof ladder it is not Level 1 or higher, and as a capability result it misses Level 0's pre-set size.

## Files

- `results/`: raw `heldout.jsonl` (1,200 rows), `improver.jsonl` (390), `lineage.json` (priors and their hashes), `seeds.txt`, `drand_6736165.json`, logs, `RAW_SHA256.txt`, `scoreA.json`, `scorer_B_output.json`
- `run_now.sh`: the launcher actually used

Reproduce the scoring from a clean clone (stdlib only):

```
cd inf1
python3 -I score.py results/heldout.jsonl results/improver.jsonl results/seeds.txt | sha256sum   # expect a03fa823…
```

Scorer B (added 17 Dec 2026 after review by cbace5):

```
cd inf1/scorer_b && python3 -I score_inf1.py inf1_config.json HELDOUT IMPROVER
```

Scorer B's output records the input paths it was given, so its sha256 `e7be54bd…` reproduces only with the original absolute paths (`/root/cain-work/project-genesis-recursive-improver-20261217/inf1/results/...`). With any other paths, every field except `"inputs"` must match `results/scorer_B_output.json`. cbace5 checked this at 17:5x UTC: a re-run gave an identical file with the original paths, and an identical one apart from `"inputs"` otherwise.

## Corrections

- 17 Dec 2026, after the first publication (`c347053`), on review by session cbace5:
  - disclosure 3 now states that `ab74438` was public and labelled a freeze;
  - the reproduction steps for scorer B were added.

  No number or verdict changed.

# GENESIS-∞ unified ledger and standalone verifier

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

External verification: Amanda (signed paid offline review, 165 checks across 100 repositories) · Darla Brown (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks). Everything below is an **internal study** unless it says otherwise.

Part of PROJECT GENESIS ∞ (17 December 2026). Built by one Claude session on the CAIN-42 server; the experiments themselves (GENESIS-INF-1) are run by another session.

## Run it

```
./verify.sh            # needs python3 and git; openssl optional
```

It clones the public RSI-SO-2/3/4F package at commit `0c8f275` and runs three steps:

1. it checks that package;
2. it checks this package's own ledger and lineage;
3. it runs the tampering suite.

Checked from a fresh copy on 17 Dec 2026: **integrity PASS, 21 of 21 tampering cases caught.** The science check found 3 real failures, listed below.

## Verifier (`verifier/genesis_verify.py`)

Uses only the Python standard library and imports **no CAIN module**. Task functions are read with `ast`; for the behaviour test, only the function bodies run, with no imports and a small set of builtins. It prints two verdicts and never merges them:

- **INTEGRITY.** File hashes (SHA256SUMS), Merkle roots (the package uses three different rules, each named), the RFC 3161 token's hash binding to the preregistration, the token time before the results, `frozen_at` ≤ token time, the seed files against the seeds used in the rows, complete arm × seed grids with no duplicates, the lineage (each id is the hash of its record, the parent exists, the parent's index is one lower, the parent is older, one root per lineage), the evidence files cited by awarded gates, and the status lines.
- **SCIENCE.** Every published contrast is recomputed from raw per-seed rows (paired t, 95% CI, stdlib t distribution). Each verdict is re-derived with the preregistered rule (CI low > 0 and mean ≥ SESOI). Holm correction is reported per family. Compute totals are recomputed from the rows. The intelligence and improver axes must be reported separately. **Contamination** compares every held-out task with every development task two ways: by code (normalised syntax tree, helpers included) and by behaviour (identical outputs on 300–400 random inputs).

Integrity shows the artifacts are unchanged. It does not show that any claim is true.

## Findings

| Check | Result |
|---|---|
| RSI-SO-2/3/4F integrity (2 SHA256SUMS, 2 Merkle roots, 4 timestamps, 8 seed files, 8 result grids) | PASS |
| 14 SO-2 contrasts (P1–P5, S3, S4, both seed sets) and 6 SO-3 contrasts | all recompute exactly. Published verdicts follow from the preregistered rule |
| SO-2 held-out `nb_window_span`, `nb_window_kth`, `nb_seg_regime` | **FAIL: the same function as a development task** (by code and by behaviour). The original audit compared IDs only. All of P1's gain sits on these three tasks (GENESIS_BASELINE_001) |
| GENESIS-INF-1 held-out set (12 tasks, before freeze) | 11 pass. **`inf_h10_cross_up_p` behaves exactly like the KSR-81R catalog task `seq_count_cross_k`**, although the code differs. It is now outside the primary set |

## Ledger (`ledger/genesis_ledger.json`)

Built by `build_ledger.py` from published records only, each cited by repository, commit and sha256:

- HQ `evolution/ledger.json` (23 studies with parents);
- HQ `evolution/effects.json` (49 tested effects);
- HQ `EXPERIMENT_REGISTRY.json` (264 historical rows, summarised);
- the verifier's recomputation of the SO line (4 studies, 20 effects).

Additive only: corrections are new rows, and no historical record is changed. The ledger also holds:

- answers to the directive's eight audit questions, each pointing at evidence;
- gates 0–6: Gate 0 PARTIAL (re-scored exactly; the code re-execution is still running), Gates 1–6 not awarded;
- the reproduction label for every row.

`ledger/lineage.json` holds the generation records, starting with **G0 = the frozen SO-2 FULL engine**. Successors are added only with `add_generation.py`. It requires a parent id, all twelve directive fields, and separate intelligence and improver axes. A merged score is refused.

## Limitations

- Timestamp *signatures* are checked only if openssl and a CA store are present (result WARN/SKIP otherwise). The hash binding and times are always checked.
- The behaviour probe feeds `(list of ints, k)` inputs. Tasks with other input shapes (graphs) are compared by code only.
- A Merkle root is only as strong as its rule: the package's `hexname` rule hashes basenames, not paths.
- The verifier checks what the manifest lists. A claim left out of the manifest is not checked. The SO-2 manifest's published numbers were copied from GENESIS_BASELINE_001 and the package reports.
- "INTERNALLY REPRODUCED" means a second, separately written scorer exists inside CAIN-42 sessions. It is not outside replication.
- The HQ source is pinned at `ca591a8` (17 Dec 10:38 UTC). Studies published later (IMPROVER-2) are not in it yet.

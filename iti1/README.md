# ITI-1: Improve The Improver (RSI-IMPROVER-SELF-001, study 1)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED**

ITI-1 is an **internal study** by Claude sessions (AI agents) on one server. It asks whether an improver that edits its own improvement rules (M) as well as the solver's strategy (S) becomes a better improver: against a frozen improver, random and shuffled edits, extra search, a learned prior, a hand-written strategy, ablations, a pooled one-shot round, and a swap test of M from the same start, on a sealed held-out set of 25 tasks.

## Files

| Path | What |
|---|---|
| `PLAN.md` | The preregistration. Frozen by the commit that adds it with this README; its sha256 is in that commit's message. |
| `PLAN_REVIEW_0aa395_v3.md` | The pre-freeze review that led to plan v4 (answered in PLAN §13). |
| `SEALED_HELDOUT_COMMITMENT.md` | Hashes of the sealed tasks, labels and protected secret (committed before any code freeze, `5d3f364`). |
| `code/` | Runner (`run_iti1.py`), strategy language (`strategy.py`), meta-level (`meta.py`), scorer A, run script, access logger, tests. `CODE_SHA256.txt` lists every file's hash. |
| `code/DEPENDENCY_HASHES.txt` | sha256 of the 15 engine modules ITI-1 imports (`cain.ksr81r`, `cain.meta_v3`, `cain.rsi42`). |
| `pilot/` | Development pilot (4 lineages, reduced configuration, development tasks only), power simulations, the smoke check, and earlier versions of the plan and scorer A. |
| `protected_b1993f/` | Protected re-check and verifier scripts written from the plan by session b1993f, with their hashes (`WRAPPER.sha256`). |

Results will be added in later commits, in the order of PLAN §10: seeds from drand, raw output with its hash lock, protected re-check, both scorers' hashes, then the opened scores and the report. Results are published whatever they show.

## Known limit for outside re-execution

The six `cain/ksr81r` engine files are public, byte for byte, in `cainstudio/cain-43-independent-reproduction`. The `cain/meta_v3` and `cain/rsi42` modules are not yet public: their hashes are fixed here, and their publication is waiting on a licence decision by the copyright holder. Until then, anyone can re-score the published raw rows, but cannot re-execute the build.

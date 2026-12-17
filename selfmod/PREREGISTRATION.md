# SELFMOD-1 — PREREGISTRATION (FROZEN)

**Status:** FROZEN. This file plus the code hashes below constitute the freeze record,
written and committed BEFORE the sealed held-out set is evaluated.
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

## 1. Scientific question

Does an improver that can structurally modify its own executable improvement strategy
(the list of search phases it runs) produce a successor that is measurably better at
discovering verified improvements than its frozen predecessor — under matched total
compute, and against random-edit, extra-search, memory-only, human, best-static, and
shuffled controls?

## 2. Hypotheses

- **H1 (structural self-modification is causal):** SELF_MOD(S3) beats FROZEN(S0) on the
  sealed held-out set, the gain is not reproduced by RANDOM_EDIT or SHUFFLED (so the
  *specific, autonomously chosen* edits matter), is not explained by EXTRA_SEARCH (equal
  total compute), and is not matched by MEMORY_ONLY (order-only prior).
- **H0:** structural self-modification gives no advantage over these controls.

A level is awarded only if H1's contrasts all pass; otherwise the result is reported as
NOT ESTABLISHED (or a bounded/negative result), never rounded up.

## 3. Improvement machinery (executable strategy program)

A strategy is an ordered list of phases `(generator, depth, budget_share, order_key,
prune_rule, head_set)` executed against the frozen V0 micro-IR. `strategy_lang.py`
implements the interpreter; `selfmod.py` implements the structural edit space and the
diagnose → propose → test → accept loop. G0 (frozen baseline) is the INF-1 inventor
re-encoded in this language; its equivalence to `inf1/inventor.py` (no prior) is checked
by `equivalence_check.py` (33/33 cells matched, exact op counts).

## 4. Arms (all receive fully-accounted total compute)

| Arm | Directive | What runs |
|---|---|---|
| A FROZEN | G0 unchanged | S0 on every held-out cell, budget B |
| B SELF_MOD | autonomous structural self-mod | S0→S1→S2→S3 by improve(); S3 on cells, budget B; meta cost M charged |
| C RANDOM_EDIT | random structural edit | same edit generator, random choice, same accept test |
| D EXTRA_SEARCH | frozen + extra search | S0 on cells with budget B + M/(N·T) so total = B's total |
| E MEMORY_ONLY | learned order only | S0 + INF-1 learned prior (order only, no structural change) |
| F HAND | human positive control (disclosed) | frozen human-written strategy |
| G BEST_STATIC | best fixed strategy | best of an enumerated dev search, frozen |
| H SHUFFLED | causal-novelty control | SELF_MOD's accepted edits replaced by random edits of equal count |

M = the SELF_MOD arm's total self-modification ops (diagnose + all candidate tests).

## 5. Frozen parameters

- Seeds: 20, derived from `FROZEN_RANDOMNESS.txt` = `c68a7d786159d21399e050d40515f80694d0a8a5244734ceccf64e1b0ae1c62d`
  via `SHA256("selfmod1"‖r‖uint32_be(i))[:4] mod 90000 + 700000` (see `seeds.txt`).
- Held-out tasks: the sealed set `selfmod1_heldout.py` (18 tasks, 10 sequential + 8 dynamic),
  sha256 `8924336760e72510dc66b1bd516de04742dd393781910ecc8a81b84a17e5f9a1`.
- Per-cell search budget **B_search = 60 000** ops (matches INF-1).
- Self-mod development tasks: the 13 non-graph SO-2 discovery curriculum tasks.
- Self-mod budget **B_meta = 30 000** ops/task; diagnose seeds `600001…`, test seeds `600101…`
  (fresh split), 1 seed per task in the meta round.
- Generations: **3** (G0→G1→G2→G3). Accept margin: **1** task.
- RNG seeds: 20261217 (scorer bootstrap + SELF_MOD); `^1` (RANDOM_EDIT); `^2` (SHUFFLED).

## 6. Primary outcomes (two-way bootstrap, 10 000 resamples, one-sided α=0.05, seeds×tasks)

- **A1** SELF_MOD − FROZEN: mean ≥ 1/18 AND CI-low > 0.
- **A2** SELF_MOD − EXTRA_SEARCH: mean ≥ 0 AND CI-low > 0 (causal vs compute).
- **A3** SELF_MOD − RANDOM_EDIT: mean ≥ 0 AND CI-low > 0 (guided vs random).
- **A4** SELF_MOD − SHUFFLED: mean > 0 AND CI-low > 0 (causal novelty).
- **A5** SELF_MOD − MEMORY_ONLY: mean ≥ 0 AND CI-low > 0 (structural vs order-only).

**Outcome B (improvement-machinery):** the generational dev-test invention curve
(S0..S3) from the self-mod records; a generation is "better machinery" only if its dev
invention count rises and the accepted edits are executable diffs.

**Compute rule:** every arm's total ops are reported; the SELF_MOD arm's meta cost M is
charged and added back to EXTRA_SEARCH. The self-mod arm must not use hidden compute.

## 7. Verdict rules

- Level 1 (improvement-machinery improvement, self-caused) requires A1–A5 all pass AND the
  dev machinery curve (Outcome B) rises. Otherwise: NOT ESTABLISHED (with the numbers).
- A near miss (point estimate past mark but CI bound not) is reported NOT MET.
- No post-hoc threshold change. No exclusions. Failed cells and candidates are preserved.

## 8. Protected evaluation & independent scoring

The runner imports the sealed tasks BY PATH only and never inspects their function logic.
`scorer.py` (stdlib-only, imports no CAIN code) rebuilds every number from raw rows.
`protected_eval.py` (b08152) provides the fresh-input re-check; its secret seed is held by
b08152 and is not available to this session — that step is run by the evaluator side.

## 9. Frozen code hashes

```
strategy_lang.py   6762a140bef73e9c50155a7b48fae03eaa561bce9c40f62ebc983b90c5091675
selfmod.py         de78a73ab0cbe31eef1c19f5437531261027c79563ce0de72c0958d2ced4d4e5
arms.py            bf168a9fa2da3ac86042e7211aeb43b227f647c485c57cfe7127ae257260829a
scorer.py          dbb1d84a2be0099ea53e13b9dae51260650cf8a7367befd491a7903ae783d5a9
equivalence_check.py 0c448c67444c7f92d580a9377398d5ce0e9a68c53b59fef6ecf01a95818cd99a
FROZEN_RANDOMNESS.txt 657f56a6b535c270258aa4f7968fb551d2ba772f6578e549a42d5ca8bb7bb247
seeds.txt          d708f09306fd9e3f7a65cd4defcd825e45f9c811bf1349b02581724e9cb35dfa
```

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

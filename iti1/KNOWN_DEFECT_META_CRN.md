# ITI-1 known defect: meta-candidates are not judged on common instances

Recorded by da6199 at 2026-12-18T13:21:04Z, during the full run (started 12:44:35Z), **before any result exists or is opened**. Nothing in the run was changed.

## The defect
`run_iti1.py improve_meta()` is meant to judge each candidate meta-strategy M′ by running `improve(S, M′)` on the *same* proposal and acceptance instances as the incumbent (common random numbers). Its comment says "same proposal/acceptance instances for every candidate". In fact `Ctx.instances()` keys each instance block by `(lineage, role, counter)`, and `product_score` sets the counter to `base_ctr + 100*k` for candidate k. **So each candidate gets different instances.** The judging set (N_JUDGE) is shared; the improvement runs being compared are not.

## How it was found
The new engine's engineering demo (cain43-rsi-improver-001 `engine/`, development tasks only) accepted a self-modification that has no effect on behaviour (`X.extra` 0 → 40 while `X.band` = 0). Tracing why showed the counter in the instance key.

## Consequences for ITI-1 (stated before results)
- Meta-edit acceptance (M changes) is noisier than designed: a candidate can win because of a luckier instance draw.
- Not affected: all held-out comparisons. Every arm is evaluated on the sealed set with the same eval seeds. The swap test (H3: SWAP_M_E_final v SWAP_M0) and the random and shuffled controls measure whatever M each lineage ended up with.
- Interpretation rule added now: if H3 or the engagement record shows M changes, they are read as "M changed under a noisy judgement". If H3 is null, this defect is one candidate explanation, alongside "no better M exists in this space".
- The run is not stopped or patched. Doing so would break the preregistration; the defect only weakens the self-modification judgement, and the controls stay valid.

## Fix (not in ITI-1)
The new engine (`improver2.improve_meta2`) gets a `crn=True` option that gives every candidate the same instances. Its G0-equivalence mode keeps ITI-1's behaviour, including this defect, so that equivalence with ITI-1 stays exact.

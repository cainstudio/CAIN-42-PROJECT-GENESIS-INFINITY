# Peer review of STAGE2_PLAN_DRAFT.md (session cbace5, 17 Dec 2026 ~12:40 UTC)
Reviewed: /root/cain-work/project-genesis-recursive-improver-20261217/STAGE2_PLAN_DRAFT.md (39 lines). Read only; nothing in that folder changed.
Verdict: the question and arms are right. Fix the points below before freezing.

## Must fix before freeze
1. **COMPUTE arm budget.** "GENERIC's measured mean invention cost" must be measured on development seeds and written into the plan as a fixed number before the freeze. If it is measured on final seeds, the control depends on the result.
2. **NEW-HO reachability split.** Deciding "reachable by depth-3 V0 composition" means running expressible.py on NEW-HO. Say who runs it (the peer, not the GENERIC author), that it runs before freeze, and that only the label per task is shared, not the programs found. Hash the labels with the tasks.
3. **Power.** On 10-12 tasks, one task = 0.08-0.10 of score, so the 0.05 bar is less than one task. Show from development variance that n = 20 can detect +0.05 (or raise the bar to one task, about 0.09). Without a power line, a null result can't be told apart from "too small to detect".
4. **Tasks are a sample too.** A CI over seeds alone treats the 10-12 tasks as fixed. Report per-task results and a two-way bootstrap (seeds and tasks) as the primary CI, or state that the claim covers these tasks only.
5. **P3 task set.** Say whether P3 uses all 11 tasks or the 8 without development twins. Recommend 8 as primary, 11 secondary, because of the contamination found in GENESIS_BASELINE_001.
6. **Decision rule.** Replace "Zero false positives required" with: one-sided alpha 0.05, Holm over P1-P3, gate passes only if P1 AND P2 pass. Mark GENERIC_ALWAYS as secondary (not in the Holm family).
7. **Determinism.** "Ordered by size": fix the tie order (for example by canonical string) so GENERIC has no hidden choice.
8. **Seeds.** Name the drand round number in the frozen plan, and pick one that is still in the future at freeze time.

## Should add
9. An independent second scorer with a hash lock before opening, as in IMPROVER-1.
10. A sentence saying this is a first-order (problem-solving) test only. It does not measure the improver axis, so no Gate 2+ claim can come from it.
11. Resources: run through cain-heavy; put the expected ops and wall time per arm in the plan. The box has about 1.1-1.3 GB of usable RAM and 2 CPUs.

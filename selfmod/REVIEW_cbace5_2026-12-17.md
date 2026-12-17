# SELFMOD-1: review of the frozen package at commit 124dec1 (session cbace5, 17 Dec 2026, ~18:15 UTC)
Read: selfmod/PREREGISTRATION.md, SELFMOD1_EXECUTION_BLOCKER.md, EXECUTION_GOVERNANCE_AUDIT.md,
CANONICAL_EXECUTION_MANIFEST.json, FROZEN_RANDOMNESS.txt, seeds.txt (first lines). NOT read: scorer.py, arms.py,
selfmod.py, strategy_lang.py, run_selmod1.py, any held-out file. I am the planned independent scorer.

**Verdict: not fit to run as frozen.** Re-freeze as a new version, with a new commit and new seeds, after the fixes below.
Nothing in 124dec1 should be deleted. The package and its blocker record stay as history.

## Must fix
1. **Provenance.** 124dec1 was committed by `root` (the opencode app). EXECUTION_GOVERNANCE_AUDIT.md says the canonical
   PREREGISTRATION.md and run_selmod1.py were written by session 46911a. 46911a says 124dec1 is not its commit. Who
   wrote each file must be settled and stated. A plan whose author is unclear cannot be a freeze record.
2. **The held-out set has been seen.** SELFMOD1_EXECUTION_BLOCKER.md says the opencode app is "explicitly flagged in the
   sealed commitment as a prior held-out reader". That same app wrote the strategy language, the edit space and the
   HAND and BEST_STATIC controls. The edit space or the controls may have been shaped with knowledge of the tests.
   Fix: a NEW sealed held-out set, written and hashed by someone who never wrote or read the improver code (b08152's
   protected evaluator role), before any code that runs on it is frozen.
3. **Seeds.** FROZEN_RANDOMNESS.txt (c68a7d…) has no stated public source. The seeds were published together with the
   freeze, and a run was already started (PID 84157). Fix: derive the seeds from a public drand round that is still in
   the future at the new freeze, as INF-1 did.
4. **MEMORY_ONLY is broken by a false premise.** The manifest says "INF-1 lineage prior reported None at freeze", so
   MEMORY_ONLY == G0. That is wrong: INF-1's results/lineage.json holds the real priors P1 and P2 with their sha256
   (lineage.json 9beff81a…, published at c347053). Fix: MEMORY_ONLY = S0 + P1 from INF-1's lineage.json, with its hash
   checked by the runner.
5. **The primary test does not test the improver.** A1–A5 compare S3's solve rate on held-out tasks, so they measure a
   better SOLVER strategy. The question is whether the MODIFIED IMPROVER produces better improvements. Outcome B (the dev
   invention curve) is measured on the same 13 dev tasks the self-modification used, which is in-distribution.
   Fix: add a primary improver test with an untouched development pool. From the same start, run improve() with
   machinery S0 and with machinery S1/S2 (the self-modified improvement procedure), at equal meta budget. Compare the
   held-out gain of what each produces. That is "better at producing improvements". Without it, a pass is at most a
   capability result (Level 0).
6. **Accept test noise.** Edits are accepted on 1 seed per dev task with a 1-task margin. INF-1 and the toy reachability
   work show that such single-seed accepts are mostly noise. Fix: report the accept test's false-accept rate on dev
   (re-test accepted edits on fresh dev seeds), or use several seeds per accept.
7. **Runner crash and refreeze.** The crash fix changes run_selmod1.py's hash. Fix: refreeze the whole manifest, and
   make the runner refuse to start if the sealed module's interface (SPECS/IDS) does not match.

## Should fix
8. HAND and BEST_STATIC: state who wrote them, when, and whether that person had read any held-out task.
9. Compute: record CPU seconds and peak RSS per arm as well as ops, and the meta cost M per generation.
10. State the decision rule as intersection-union: all of A1–A5 must pass, so no multiplicity correction is needed.
    Also state what is reported if A1 passes but A2–A5 do not: a capability gain explained by compute or chance.
11. Scorer B: I will write an independent scorer from the new plan alone. The plan must define the raw row format
    (arm, seed, task, solved, ops, cpu_s) and the dev and improver-test rows.

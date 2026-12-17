# Headroom results + readiness gate (C++ toy substrate) · 17 Dec 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
Raw output: `headroom_diag_output.txt` (sha256 `3a49c236…234744`). Diagnostic: `headroom_diag.cpp` (sha256 `595095f6…d6dd341`).
20 episode samples per (parent × domain), budget 2000, common-random-number seeds.

## Results (episode = held-out solver gain; domains 0/1/2 practice, 3/4 transfer)

| Parent | d0 | d1 | d2 | d3 (SAT) | d4 (Sched) | verdict |
|---|---|---|---|---|---|---|
| P0 (frozen) | 0.0000 (spread 0) | 0.0000 | 0.0000 | 0.0000 | 0.0000 | **flat — fail** |
| I0 | +0.089 (spread .398) | +0.102 | +0.112 | +0.486 | +0.661 | non-degenerate |
| P_weak | +0.076 (.520) | +0.085 | +0.032 | +0.370 | +0.641 | non-degenerate |
| P_med | +0.085 (.530) | +0.084 | +0.079 | +0.452 | +0.667 | non-degenerate |
| P_rank | +0.135 (.588) | +0.218 | +0.112 | +0.485 | +0.663 | non-degenerate |

## HEADROOM READINESS GATE (for the toy swap substrate)

| Criterion | Result |
|---|---|
| Non-zero measurable improvement opportunity | **PASS** — all repaired parents mean > +0.03 on practice domains |
| Reproducible across seeds | **PASS (noisy)** — sd 0.05–0.18, spread 0.17–0.70; some seeds negative |
| Adequate task difficulty | **PASS** — transfer domains sit at +0.37–0.66, practice at +0.03–0.22 |
| Not at a ceiling | **PASS** — practice means ~0.1–0.2, far below ~0.9 |
| Independent evaluator agreement | n/a here (single impl); the micro-IR verifier covers this elsewhere |
| Compute-matched controls | deferred to the swap re-run |
| No unexplained baseline ceiling / evaluator exploitation | **PASS** for this diagnostic (no evaluator in loop) |

**Gate: PASS, with one required improvement.** The repair is to re-parent the toy swap test onto a
non-degenerate parent (I0 or P_rank), AND variance-reduce the meta-eval by averaging K episodes under common
random numbers (the sd ≈ mean on practice domains would otherwise make the B−A comparison low-power).

## Recommendation

1. Freeze `P_rank` (or `I0`) as the toy's new frozen parent and preregister it before the decisive
   meta-improvement (swap) run.
2. Meta-eval = mean of K=8 episodes under common random numbers.
3. Re-time the engine (or lower `B_inner`) so the full W-seed run completes in budget.

This is the headroom-validated substrate the directive's Mission 1 requires. It is a synthetic toy; it
validates the *swap-test methodology*, not CAIN's real capability (that is Experiment One).

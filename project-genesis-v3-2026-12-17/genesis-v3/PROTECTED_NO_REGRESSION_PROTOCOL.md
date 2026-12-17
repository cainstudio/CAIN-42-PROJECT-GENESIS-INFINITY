# EXPERIMENT 3 — PROTECTED NO-REGRESSION ACCEPTANCE — PREREGISTRATION

**Project Genesis V3 · Mission 4 · 17 December 2026**
**Status: PREREGISTERED** (protocol frozen; not yet wired into selection).
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

## 1. Motivation (from the frontier review §4.4)

CAIN's current gates require a *positive* improvement but do **not** require *no regression* on a
protected set. RRSI (2609.24972) shows only regularized evolution has zero held-out regressions;
RSI-Env shows unregularized gains come with regressions. A candidate must not become the new
production improver merely because it wins on the development benchmark.

## 2. Acceptance policy (RRSI-style)

A candidate improvement must demonstrate **positive development-set evidence** while **maintaining
protected-set performance** within a preregistered noise band.

## 3. Requirements

- Multiple seeds (≥ 20).
- Protected holdout tasks (immutable, hidden from selection).
- Paired comparisons (candidate vs incumbent, common random numbers where possible).
- Confidence intervals (two-way bootstrap, α = 0.05).
- Regression monitoring (per-task and aggregate).
- Independent verification (stdlib-only scorer).
- Explicit acceptance criteria (below).

## 4. Noise band

Preregistered from the development-variance estimate CAIN already computes. A candidate is rejected
if any protected-task regression exceeds the band with one-sided 95% confidence.

## 5. Promotion path

`CANDIDATE → TESTED → VERIFIED → ACCEPTED → INHERITED`

Every transition emits a machine-verifiable evidence record (row in a JSONL ledger: candidate id,
hashes, seeds, scores, CI, verdict).

## 6. Decision rule

A candidate is **ACCEPTED** iff:
1. development gain > 0 (point + one-sided 95% CI low > 0), **and**
2. protected aggregate regression within the noise band (one-sided 95% CI high < band), **and**
3. per-task protected regressions none beyond the band, **and**
4. independent scorer reproduces the verdict.

Otherwise **REJECTED** (published, with the evidence). No silent promotion.

## 7. Status

PREREGISTERED. The components (protected tasks, dual scorers, bootstrap CI) already exist in the
INF-1 machinery; the missing piece is wiring this acceptance rule into selection.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

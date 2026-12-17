"""GENESIS V4 Experiment Three integrity gate (Mission 4).
Stdlib only. Implements the protected no-regression promotion path:
  CANDIDATE -> TESTED -> VERIFIED -> ACCEPTED|REJECTED|BLOCKED
A candidate cannot be promoted on a development score alone. Every promotion must satisfy
(a) positive development gain with CI, (b) protected-set no-regression within the preregistered noise
band, (c) independent scorer agreement, (d) complete evidence. No acceptance threshold is tunable here.
usage:
  promotion_gate.py CANDIDATE_JSON      # evaluate one candidate record -> prints a decision record
  promotion_gate.py --selftest          # run the built-in behaviour tests
"""
import sys, json

STATUSES = ["CANDIDATE", "TESTED", "VERIFIED", "ACCEPTED", "REJECTED", "BLOCKED"]


def decide(cand):
    """cand: dict with preregistered fields. Returns (status, reasons[])."""
    reasons = []
    dev = cand.get("dev_gain_estimate")
    dev_lo = cand.get("dev_gain_ci_low")
    prot = cand.get("protected_regression_estimate")   # positive = regression
    prot_hi = cand.get("protected_regression_ci_high")
    band = cand.get("noise_band")
    per_task_reg = cand.get("per_task_regressions", {})
    scorer_agree = cand.get("independent_scorer_agrees")
    evidence = cand.get("evidence_complete", False)

    if dev is None or prot is None or scorer_agree is None:
        return "CANDIDATE", ["missing fields: not yet tested"]

    if not evidence:
        return "BLOCKED", ["incomplete evidence record"]

    tested = "TESTED"
    # (1) positive development gain with one-sided 95% CI
    dev_ok = (dev is not None and dev > 0 and (dev_lo is None or dev_lo > 0))
    # (2) no protected regression beyond the preregistered noise band
    prot_ok = (prot_hi is not None and prot_hi < band) and (
        all(v < band for v in per_task_reg.values()) if per_task_reg else True)
    # (3) independent scorer agreement
    # (4) reproducibility (evidence complete)

    if not dev_ok:
        reasons.append("development gain not > 0 with CI")
    if not prot_ok:
        reasons.append("protected regression exceeds noise band")
    if not scorer_agree:
        reasons.append("independent scorer disagrees")
    if dev_ok and prot_ok and scorer_agree:
        return "VERIFIED", reasons
    return "TESTED", reasons


def verdict(cand):
    status, reasons = decide(cand)
    if status == "VERIFIED":
        status = "ACCEPTED"
    if status == "TESTED" and reasons:
        status = "REJECTED"
    return dict(candidate_id=cand.get("candidate_id"), parent_id=cand.get("parent_id"),
                status=status, reasons=reasons, evidence=cand)


def selftest():
    base = dict(candidate_id="c1", parent_id="p0", dev_gain_estimate=0.12, dev_gain_ci_low=0.03,
                protected_regression_estimate=0.01, protected_regression_ci_high=0.02,
                noise_band=0.05, per_task_regressions={"t1": 0.01, "t2": 0.02},
                independent_scorer_agrees=True, evidence_complete=True)
    cases = []
    cases.append(("accept good candidate", dict(base), "ACCEPTED"))
    cases.append(("reject no dev gain", {**base, "dev_gain_estimate": 0.0, "dev_gain_ci_low": -0.01}, "REJECTED"))
    cases.append(("reject regression", {**base, "protected_regression_ci_high": 0.08}, "REJECTED"))
    cases.append(("reject scorer disagreement", {**base, "independent_scorer_agrees": False}, "REJECTED"))
    cases.append(("block incomplete evidence", {**base, "evidence_complete": False}, "BLOCKED"))
    cases.append(("candidate missing fields", {"candidate_id": "c2"}, "CANDIDATE"))
    ok = True
    for name, cand, expect in cases:
        got = verdict(cand)["status"]
        print(f"{'PASS' if got == expect else 'FAIL'}  {name}: expected {expect}, got {got}")
        ok = ok and got == expect
    print("SELFTEST", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        sys.exit(selftest())
    cand = json.load(open(sys.argv[1]))
    print(json.dumps(verdict(cand), indent=1))

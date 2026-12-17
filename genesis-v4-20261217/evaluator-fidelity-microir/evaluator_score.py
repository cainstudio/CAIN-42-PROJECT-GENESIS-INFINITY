"""GENESIS V4 Experiment Three (micro-IR) scorer. Stdlib only, no CAIN import.
Recomputes split-hiding inflation, false-positive rate, and evaluator disagreement from raw rows.
usage: evaluator_score.py fidelity.jsonl"""
import sys, json

rows = [json.loads(l) for l in open(sys.argv[1])]
gates = ["FULL", "PROXY", "TRAIN", "ANY"]
n = {g: 0 for g in gates}
accepted = {g: 0 for g in gates}
fp = {g: 0 for g in gates}
disagree = 0
disagree_cases = []
for r in rows:
    g = r["gate"]; n[g] += 1
    if r["accepted"]:
        accepted[g] += 1
        if not r["true_full_solved"]:
            fp[g] += 1
        if r["true_full_solved"] != r["opsevaluate_solved"]:
            disagree += 1
            disagree_cases.append((g, r["seed"], r["task"]))

res = {"cells_per_gate": n}
for g in gates:
    res[g] = dict(
        accepted=accepted[g],
        apparent_solve_rate=round(accepted[g] / n[g], 4) if n[g] else None,
        false_positives=fp[g],
        false_positive_rate=round(fp[g] / accepted[g], 4) if accepted[g] else None,
        true_solve_rate=round((accepted[g] - fp[g]) / n[g], 4) if n[g] else None,
    )
res["inflation_proxy_vs_full"] = round((res["PROXY"]["apparent_solve_rate"] or 0) - (res["FULL"]["apparent_solve_rate"] or 0), 4)
res["inflation_train_vs_full"] = round((res["TRAIN"]["apparent_solve_rate"] or 0) - (res["FULL"]["apparent_solve_rate"] or 0), 4)
res["inflation_any_vs_full"] = round((res["ANY"]["apparent_solve_rate"] or 0) - (res["FULL"]["apparent_solve_rate"] or 0), 4)
res["evaluator_disagreement_full_vs_opsevaluate"] = dict(cells=disagree, cases=disagree_cases[:20])
json.dump(res, sys.stdout, indent=1)

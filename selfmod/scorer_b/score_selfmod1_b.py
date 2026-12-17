"""SELFMOD-1 independent scorer B (session cbace5). Written from selfmod/PREREGISTRATION.md (frozen at 124dec1) only.
Its author never opened selfmod/scorer.py, arms.py, selfmod.py, strategy_lang.py or any runner, nor the sealed task file.
Stdlib only; imports nothing from CAIN.

Usage: python3 -I score_selfmod1_b.py SEEDS_TXT HELDOUT_JSONL [ARMS_META_JSON]

Rules taken from PREREGISTRATION.md section 6 and 7:
  score(arm, seed) = mean over the 18 held-out tasks of solved (bool).
  Contrast X - Y = mean over seeds of score_X - score_Y.
  CI-low: two-way bootstrap (seeds and tasks resampled independently), 10,000 resamples, RNG seed 20261217,
          one-sided alpha 0.05, percentile bound = sorted value at index floor(0.05 * 10000) (same rule scorer B used for INF-1).
  A1 SELF_MOD - FROZEN       : mean >= 1/18 and CI-low > 0
  A2 SELF_MOD - EXTRA_SEARCH : mean >= 0    and CI-low > 0
  A3 SELF_MOD - RANDOM_EDIT  : mean >= 0    and CI-low > 0
  A4 SELF_MOD - SHUFFLED     : mean >  0    and CI-low > 0
  A5 SELF_MOD - MEMORY_ONLY  : mean >= 0    and CI-low > 0
  Level 1 needs A1-A5 all pass AND Outcome B (dev machinery curve rises). Outcome B is not computed from held-out rows;
  this scorer only reports what ARMS_META contains, if given, and leaves Outcome B to be read by hand.
  A near miss (point past the mark, CI bound not) is NOT MET. No exclusions: a missing or duplicated cell = refusal.
"""
import hashlib
import json
import math
import random
import sys

ARMS = ["FROZEN", "SELF_MOD", "RANDOM_EDIT", "EXTRA_SEARCH", "MEMORY_ONLY", "HAND", "BEST_STATIC", "SHUFFLED"]
TESTS = [("A1", "FROZEN", 1 / 18, True), ("A2", "EXTRA_SEARCH", 0.0, True), ("A3", "RANDOM_EDIT", 0.0, True),
         ("A4", "SHUFFLED", 0.0, False), ("A5", "MEMORY_ONLY", 0.0, True)]  # (name, control, mark, mark_inclusive)
R, BOOT_SEED, ALPHA = 10000, 20261217, 0.05


def main():
    seeds = [int(x) for x in open(sys.argv[1]).read().split()]
    rows = [json.loads(l) for l in open(sys.argv[2]) if l.strip().startswith("{")]
    tasks = sorted({r["task"] for r in rows})
    g, dup = {}, 0
    for r in rows:
        if not isinstance(r["solved"], bool):
            raise ValueError(f"solved must be bool: {r}")
        k = (r["arm"], int(r["seed"]), r["task"])
        dup += k in g
        g[k] = r
    missing = [(a, s, t) for a in ARMS for s in seeds for t in tasks if (a, s, t) not in g]
    extra = [k for k in g if k[0] not in ARMS or k[1] not in seeds]
    out = {"scorer": "SELFMOD-1 scorer B (cbace5)",
           "inputs_sha256": {p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in sys.argv[1:]},
           "n_rows": len(rows), "n_seeds": len(seeds), "n_tasks": len(tasks), "n_duplicates": dup,
           "n_missing": len(missing), "missing": missing[:20], "n_extra": len(extra)}
    if dup or missing or extra or len(tasks) != 18 or len(seeds) != 20 or len(set(seeds)) != 20:
        out["verdict"] = "REFUSED: grid is not 8 arms x 20 seeds x 18 tasks, or has duplicates/extras"
        print(json.dumps(out, indent=1, sort_keys=True))
        sys.exit(1)

    def S(a, ss, tt):
        return sum(g[(a, s, t)]["solved"] for s in ss for t in tt) / (len(ss) * len(tt))

    rng = random.Random(BOOT_SEED)
    draws = [([rng.choice(seeds) for _ in seeds], [rng.choice(tasks) for _ in tasks]) for _ in range(R)]
    tests = {}
    for name, ctl, mark, incl in TESTS:
        point = S("SELF_MOD", seeds, tasks) - S(ctl, seeds, tasks)
        boot = sorted(S("SELF_MOD", ss, tt) - S(ctl, ss, tt) for ss, tt in draws)
        low = boot[int(math.floor(ALPHA * R))]
        ok_mark = point >= mark if incl else point > mark
        tests[name] = {"control": ctl, "point": point, "ci_low": low, "mark": mark,
                       "mark_rule": ">=" if incl else ">", "pass": bool(ok_mark and low > 0),
                       "near_miss": bool(ok_mark and not low > 0)}
    per_task = {t: {a: sum(g[(a, s, t)]["solved"] for s in seeds) / len(seeds) for a in ARMS} for t in tasks}
    ops = {a: sum(int(g[(a, s, t)]["ops"]) for s in seeds for t in tasks) for a in ARMS}
    cpu = {a: round(sum(float(g[(a, s, t)].get("cpu_s", 0) or 0) for s in seeds for t in tasks), 2) for a in ARMS}
    out.update({"solve_rate": {a: S(a, seeds, tasks) for a in ARMS}, "tests": tests, "per_task_solve_rate": per_task,
                "heldout_ops_total": ops, "heldout_cpu_s_total": cpu,
                "A1_to_A5_all_pass": all(t["pass"] for t in tests.values()),
                "level1_note": "Level 1 also needs Outcome B (dev machinery curve rises); read it from the self-mod records"})
    if len(sys.argv) > 3:
        meta = open(sys.argv[3], "rb").read()
        out["arms_meta_sha256"] = hashlib.sha256(meta).hexdigest()
        out["arms_meta_top_keys"] = sorted(json.loads(meta).keys())
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

"""Independent statistics core for the GENESIS-INF-1 second scorer (session cbace5).
Written without reading any scorer from session 46911a. Python stdlib only, imports nothing from CAIN.

Input everywhere: a dict  score[arm][seed][task] -> 0/1 (solved) and ops[arm][seed][task] -> int.
Paired comparisons use only (seed, task) cells present in both arms; missing cells are reported, never filled.
"""
import math
import random


def per_seed_means(score, arm, seeds, tasks):
    return [sum(score[arm][s][t] for t in tasks) / len(tasks) for s in seeds]


def paired_diff(score, a, b, seeds, tasks):
    """Mean over seeds of (arm a solve rate - arm b solve rate) on the given tasks."""
    da = per_seed_means(score, a, seeds, tasks)
    db = per_seed_means(score, b, seeds, tasks)
    return sum(x - y for x, y in zip(da, db)) / len(seeds)


def two_way_bootstrap(score, a, b, seeds, tasks, resamples, rng_seed):
    """Resample seeds AND tasks with replacement. Returns the sorted list of bootstrap differences."""
    rng = random.Random(rng_seed)
    out = []
    for _ in range(resamples):
        ss = [rng.choice(seeds) for _ in seeds]
        tt = [rng.choice(tasks) for _ in tasks]
        out.append(paired_diff(score, a, b, ss, tt))
    out.sort()
    return out


def one_sided_lower(boot, alpha):
    """Lower confidence bound for a one-sided test at level alpha (percentile method)."""
    k = max(0, int(math.floor(alpha * len(boot))) - 1)
    return boot[k]


def one_sided_p(boot, margin=0.0):
    """Bootstrap p-value for H0: diff <= margin (share of resamples at or below margin, +1 smoothing)."""
    n_le = sum(1 for d in boot if d <= margin)
    return (n_le + 1) / (len(boot) + 1)


def holm(pvals, alpha):
    """pvals: dict name -> p. Returns dict name -> reject (bool) under Holm step-down at family level alpha."""
    order = sorted(pvals, key=lambda k: pvals[k])
    m = len(order)
    reject = {k: False for k in pvals}
    for i, k in enumerate(order):
        if pvals[k] <= alpha / (m - i):
            reject[k] = True
        else:
            break
    return reject


def ops_ratio(ops, a, b, seeds, tasks):
    """Total ops of arm a / total ops of arm b over the same cells."""
    ta = sum(ops[a][s][t] for s in seeds for t in tasks)
    tb = sum(ops[b][s][t] for s in seeds for t in tasks)
    return ta / tb if tb else float("inf")


def _self_test():
    rng = random.Random(1)
    seeds, tasks = list(range(20)), list(range(12))
    score = {"X": {}, "Y": {}, "Z": {}}
    for s in seeds:
        score["X"][s] = {t: 1 if rng.random() < 0.6 else 0 for t in tasks}
        score["Y"][s] = {t: 1 if rng.random() < 0.4 else 0 for t in tasks}
        score["Z"][s] = dict(score["Y"][s])  # identical arm: diff must be exactly 0
    assert paired_diff(score, "Z", "Y", seeds, tasks) == 0.0
    boot = two_way_bootstrap(score, "X", "Y", seeds, tasks, 2000, 7)
    assert boot == two_way_bootstrap(score, "X", "Y", seeds, tasks, 2000, 7), "not deterministic"
    assert one_sided_lower(boot, 0.05) > 0, "clear +0.2 effect should have lower bound > 0"
    assert one_sided_p(two_way_bootstrap(score, "Z", "Y", seeds, tasks, 500, 7), 0.0) > 0.5
    r = holm({"P1": 0.01, "P2": 0.04, "P3": 0.03}, 0.05)
    assert r == {"P1": True, "P2": False, "P3": False}, r  # 0.01<=0.0167, 0.03>0.025 stops
    assert holm({"a": 0.01, "b": 0.02}, 0.05) == {"a": True, "b": True}
    print("stats2 self-test: all checks pass")


if __name__ == "__main__":
    _self_test()

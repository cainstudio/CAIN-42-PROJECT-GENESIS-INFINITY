"""GENESIS INFINITY Mission 1: substrate headroom diagnostic.
Stdlib only, deterministic, fixed seeds. Establishes whether a parent improver has a nonzero,
reproducible improvement gradient -- the exact property the C++ swap substrate (zero-gain parent)
lacked. Synthetic numeric domain, explicitly labeled as such.

Domain:
  A solver is a vector theta in [0,1]^d. A task is a hidden target c in [0,1]^d.
    score(theta) = -mean((theta - c)^2)        (0 = perfect, negative otherwise)
  An improver maps (theta0, task) -> theta_final under a fixed eval budget. gain = final - start.

  Parent P0 = "random search": spend the whole budget sampling independent points, keep the best.
              Weak but non-degenerate (it has a principled weakness: no local refinement).
  Improved P1 = "hill-climb": greedy local refinement from the best of a few random probes,
              SAME eval budget. This is the improvement direction the substrate must expose.

Readiness gate (all must hold):
  G1  P0 mean gain > 0                (parent is not degenerate)
  G2  P1 - P0 mean gain > 0 with one-sided 95% CI low > 0   (headroom exists)
  G3  reproducible on an independent reseed
"""
import random, json, statistics as st


def score(theta, c):
    return -sum((t - cc) ** 2 for t, cc in zip(theta, c)) / len(c)


def rand_vec(rng, d):
    return [rng.uniform(0, 1) for _ in range(d)]


def random_search(c, theta0, budget, rng):
    best = score(theta0, c)
    for _ in range(budget):
        sc = score(rand_vec(rng, len(c)), c)
        if sc > best:
            best = sc
    return best


def hill_climb(c, theta0, budget, rng, step=0.15, probes=5):
    best = score(theta0, c)
    best_theta = list(theta0)
    # spend a few probes finding a good start, then refine locally
    for _ in range(probes):
        t = rand_vec(rng, len(c))
        sc = score(t, c)
        if sc > best:
            best, best_theta = sc, list(t)
    remaining = budget - probes
    for _ in range(remaining):
        cand = [min(1.0, max(0.0, t + rng.uniform(-1, 1) * step)) for t in best_theta]
        sc = score(cand, c)
        if sc > best:
            best, best_theta = sc, cand
    return best


def one_seed(seed, d, budget):
    rng = random.Random(seed)
    c = rand_vec(rng, d)
    theta0 = [0.5] * d
    base = score(theta0, c)
    b0 = random_search(c, theta0, budget, random.Random(seed + 1))
    b1 = hill_climb(c, theta0, budget, random.Random(seed + 2))
    return base, b0, b1


def boot_ci(vals, n=10000, seed=424242):
    rng = random.Random(seed)
    v = vals
    mean = st.mean(v)
    means = sorted(st.mean([v[rng.randrange(len(v))] for _ in v]) for _ in range(n))
    return mean, means[int(0.05 * n)], means[int(0.95 * n)]


def run(seeds, d, budget, offset=0):
    g0, g1, deltas = [], [], []
    for s in range(seeds):
        base, b0, b1 = one_seed(offset + s, d, budget)
        g0.append(b0 - base)
        g1.append(b1 - base)
        deltas.append((b1 - base) - (b0 - base))
    return g0, g1, deltas


def main(d=6, budget=200, seeds=200):
    g0, g1, deltas = run(seeds, d, budget, offset=0)
    m0, lo0, hi0 = boot_ci(g0)
    m1, lo1, hi1 = boot_ci(g1)
    md, lod, hid = boot_ci(deltas)
    g0b, g1b, db = run(seeds, d, budget, offset=1_000_000)  # independent reseed
    m0b, m1b, mdb = st.mean(g0b), st.mean(g1b), st.mean(db)
    res = dict(
        study="GENESIS-INFINITY-M1-HEADROOM",
        domain="synthetic numeric (solver=vector, improver=search procedure)",
        d=d, budget=budget, n_seeds=seeds,
        parent_random_gain=round(m0, 5), parent_ci=[round(lo0, 5), round(hi0, 5)],
        improved_hillclimb_gain=round(m1, 5), improved_ci=[round(lo1, 5), round(hi1, 5)],
        headroom=round(md, 5), headroom_ci=[round(lod, 5), round(hid, 5)],
        recheck_parent_gain=round(m0b, 5), recheck_improved_gain=round(m1b, 5),
        recheck_headroom=round(mdb, 5),
        gate_G1_parent_nonzero=bool(m0 > 0),
        gate_G2_headroom_positive=bool(md > 0 and lod > 0),
        gate_G3_reproducible=bool(md > 0 and mdb > 0),
    )
    res["verdict"] = ("READY: substrate has reproducible headroom" if all(
        [res["gate_G1_parent_nonzero"], res["gate_G2_headroom_positive"], res["gate_G3_reproducible"]])
        else "NOT READY: substrate headroom gate failed")
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))

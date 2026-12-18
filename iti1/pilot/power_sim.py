"""ITI-1 power and coverage simulation from the development pilot (b5544a, 18 Dec 2026).

Estimates variance components of the per-(lineage, task) difference E_final - A_FROZEN from the pilot's
development evaluation, then simulates the frozen test: two-way bootstrap over lineages x tasks
(10,000 resamples in the real test; fewer here for speed), one-sided 95% lower bound, pass = mean >= 0.04
and lower bound > 0. Reports power at true effects 0.04/0.08/0.12 and lower-bound coverage at effect 0,
for L = 5, 8, 10, with 25 tasks.
  python3 -I pilot/power_sim.py pilot/L*.deveval.jsonl
"""
import sys, json, collections
import numpy as np

rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
arms = sorted({r["arm"] for r in rows})
e_final = max((a for a in arms if a.startswith("E_FULL_G")), key=lambda a: int(a.rsplit("G", 1)[1]))
cell = collections.defaultdict(list)
for r in rows:
    ok = r["solved"] and r["ops"] <= r["budget"]
    cell[(r["arm"], r["lineage"], r["task"])].append(1.0 if ok else 0.0)
lins = sorted({r["lineage"] for r in rows}); tasks = sorted({r["task"] for r in rows})


def mat(arm):
    return np.array([[np.mean(cell[(arm, l, t)]) for t in tasks] for l in lins])


print("pilot lineages", lins, "tasks", len(tasks), "E final arm", e_final)
for a in arms:
    print(f"  {a:22s} mean solve {mat(a).mean():.4f}")
D = mat(e_final) - mat("A_FROZEN")
grand = D.mean()
lin_eff = D.mean(1) - grand; task_eff = D.mean(0) - grand
resid = D - grand - lin_eff[:, None] - task_eff[None, :]
sd_l = lin_eff.std(ddof=1); sd_t = task_eff.std(ddof=1)
sd_e = np.sqrt((resid ** 2).sum() / max(1, (len(lins) - 1) * (len(tasks) - 1)))
print(f"observed E_final - A on dev: {grand:+.4f}; sd lineage {sd_l:.4f}, sd task {sd_t:.4f}, sd resid {sd_e:.4f}")
# Floor the components so a quiet pilot does not give false comfort.
sd_l, sd_t, sd_e = max(sd_l, 0.02), max(sd_t, 0.05), max(sd_e, 0.05)
print(f"simulation uses (floored) sd lineage {sd_l:.4f}, sd task {sd_t:.4f}, sd resid {sd_e:.4f}")

rng = np.random.default_rng(7)
NB, NSIM, T = 2000, 400, 25


def test(d):
    L = d.shape[0]
    li = rng.integers(0, L, (NB, L)); ti = rng.integers(0, T, (NB, T))
    bs = np.array([d[li[b]][:, ti[b]].mean() for b in range(NB)])
    return d.mean(), np.quantile(bs, 0.05)


print("\n L  effect  power(pass)  P(LB>0)  coverage(LB<=true)")
for L in (5, 8, 10):
    for eff in (0.0, 0.04, 0.08, 0.12):
        npass = nlb = ncov = 0
        for _ in range(NSIM):
            d = eff + rng.normal(0, sd_l, (L, 1)) + rng.normal(0, sd_t, (1, T)) + rng.normal(0, sd_e, (L, T))
            m, lb = test(d)
            npass += (m >= 0.04 and lb > 0); nlb += lb > 0; ncov += lb <= eff
        print(f"{L:2d}  {eff:5.2f}   {npass/NSIM:9.3f}  {nlb/NSIM:7.3f}  {ncov/NSIM:8.3f}")

# H4: four generation transitions, each must have mean > 0 and p <= 0.05; per-transition true effect eff_g.
print("\nH4 (all four transitions pass), per-transition true effect")
print(" L  eff/gen  P(one transition)  P(all four)")
NS4 = 200
for L in (5, 8, 10, 15):
    for eff in (0.04, 0.0625, 0.08):
        one = 0; allf = 0
        for _ in range(NS4):
            ok = []
            for _g in range(4):
                d = eff + rng.normal(0, sd_l, (L, 1)) + rng.normal(0, sd_t, (1, T)) + rng.normal(0, sd_e, (L, T))
                li = rng.integers(0, L, (NB, L)); ti = rng.integers(0, T, (NB, T))
                bs = np.array([d[li[b]][:, ti[b]].mean() for b in range(NB)])
                ok.append(d.mean() > 0 and (bs <= 0).mean() <= 0.05)
            one += ok[0]; allf += all(ok)
        print(f"{L:2d}  {eff:6.4f}   {one/NS4:15.3f}  {allf/NS4:10.3f}")

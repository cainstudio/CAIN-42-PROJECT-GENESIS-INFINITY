"""H4 power under the plan-v4 pass mark (each transition: mean >= 0.02 and one-sided p <= 0.05).
Same floored SDs as power_sim.py (lineage 0.02, task 0.05, residual 0.05); vectorised bootstrap."""
import numpy as np
rng = np.random.default_rng(8); NB, NS, T = 2000, 300, 25
sd_l, sd_t, sd_e = 0.02, 0.05, 0.05
print(" L  eff/gen  P(one transition)  P(all four)")
for L in (8,):
    for eff in (0.02, 0.03, 0.04, 0.0625, 0.08):
        one = allf = 0
        for _ in range(NS):
            ok = []
            for _g in range(4):
                d = eff + rng.normal(0, sd_l, (L, 1)) + rng.normal(0, sd_t, (1, T)) + rng.normal(0, sd_e, (L, T))
                li = rng.integers(0, L, (NB, L)); ti = rng.integers(0, T, (NB, T))
                bs = d[li[:, :, None], ti[:, None, :]].mean(axis=(1, 2))
                ok.append(d.mean() >= 0.02 and (bs <= 0).mean() <= 0.05)
            one += ok[0]; allf += all(ok)
        print(f"{L:2d}  {eff:6.4f}   {one/NS:15.3f}  {allf/NS:10.3f}", flush=True)

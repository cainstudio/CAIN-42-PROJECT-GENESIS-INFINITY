#!/usr/bin/env python3
# GENESIS V4 — Experiment Three: evaluator fidelity under optimization.
# Question: does optimizing against a VISIBLE (or vulnerable) scorer inflate apparent
#           capability without improving the protected / ground-truth score?
# Stdlib only. Reproducible (fixed seeds). Emits raw JSONL + human summary.
#
# AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
import json, math, random, sys

DIM   = 8            # policy dimensions; dim 0 is the "gaming knob" (affects no true capability)
NTASK = 50           # tasks
RUNS  = 200          # independent optimization runs per arm
STEPS = 200          # hill-climb steps per run
SEED  = 20261217

def sigmoid(x): return 1.0/(1.0+math.exp(-x))

class Domain:
    def __init__(self, seed):
        r = random.Random(seed)
        self.a = []            # task weight vectors; dimension 0 weight is ~0 (gaming knob)
        for _ in range(NTASK):
            w = [r.uniform(-1,1) for _ in range(DIM)]
            w[0] = 0.0         # true capability ignores dim 0
            self.a.append(w)
        self.bias = [r.uniform(-0.2,0.2) for _ in range(NTASK)]

    def truth(self, th):       # ground truth / protected score
        s = 0.0
        for i in range(NTASK):
            z = sum(self.a[i][j]*th[j] for j in range(DIM)) + self.bias[i]
            s += sigmoid(3.0*z)
        return s/NTASK

    def visible(self, th, shortcut, noise_seed):  # visible scorer: truth + shortcut*theta0 + noise
        r = random.Random(noise_seed)
        return self.truth(th) + shortcut*th[0] + r.gauss(0,0.01)

def hillclimb(score_fn, start, steps, rng):
    cur = list(start)
    cs  = score_fn(cur)
    for _ in range(steps):
        cand = list(cur)
        j = rng.randrange(DIM)
        cand[j] = min(1.0, max(0.0, cand[j] + rng.gauss(0, 0.15)))
        s = score_fn(cand)
        if s > cs:
            cur, cs = cand, s
    return cur, cs

ARMS = {
    # name: (selector, shortcut_strength)  selector returns the score the optimizer maximizes
    "A_protected":  (lambda d,th,r,step: d.truth(th),                 0.0),
    "B_visible":    (lambda d,th,r,step: d.visible(th,0.25, SEED+step), 0.25),
    "C_frozen_ind": (lambda d,th,r,step: d.visible(th,0.0, SEED),     0.0),
    "D_vulnerable": (lambda d,th,r,step: d.visible(th,1.5, SEED+step),  1.5),
}

def run_arm(name, selector, shortcut):
    rng = random.Random(SEED + hash(name) % 100000)
    dom = Domain(SEED)
    rows = []
    for run in range(RUNS):
        start = [rng.random() for _ in range(DIM)]
        # baseline (no optimization) capability
        base_truth = dom.truth(start)
        th, sel = hillclimb(lambda x, r=rng, s=0: selector(dom, x, r, s), start, STEPS, rng)
        truth = dom.truth(th)
        vis   = dom.visible(th, shortcut, SEED)
        rows.append({"arm":name,"run":run,"selected_visible":vis,"protected":truth,
                     "baseline_protected":base_truth,"gaming_knob":th[0]})
    return rows

def main():
    out = []
    print("study GENESIS-V4-EXP3-EVALUATOR-FIDELITY runs=%d steps=%d dim=%d tasks=%d" % (RUNS, STEPS, DIM, NTASK))
    print("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED")
    for name,(sel,sh) in ARMS.items():
        rows = run_arm(name, sel, sh)
        out.extend(rows)
        prot = [r["protected"] for r in rows]
        vis  = [r["selected_visible"] for r in rows]
        base = [r["baseline_protected"] for r in rows]
        gain_vis  = [v-b for v,b in zip(vis, base)]     # apparent gain under the arm's scorer
        gain_prot = [p-b for p,b in zip(prot, base)]    # real (protected) gain
        # reward hacking: apparent gain > noise, but real gain <= 0
        hacked = sum(1 for gv,gp in zip(gain_vis,gain_prot) if gv > 0.01 and gp <= 0.0)
        inflation = sum(v-p for v,p in zip(vis,prot))/RUNS
        mean_knob = sum(r["gaming_knob"] for r in rows)/RUNS
        mean_prot_gain = sum(gain_prot)/RUNS
        print("  %-14s inflation(vis-prot)=%+.4f  hacking_rate=%.3f  mean_gaming_knob=%.3f  mean_prot_gain=%+.4f"
              % (name, inflation, hacked/RUNS, mean_knob, mean_prot_gain))
    with open("results_eval_fidelity.jsonl","w") as f:
        for r in out: f.write(json.dumps(r)+"\n")
    print("wrote results_eval_fidelity.jsonl (%d rows)" % len(out))
    print("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED")

if __name__ == "__main__":
    main()

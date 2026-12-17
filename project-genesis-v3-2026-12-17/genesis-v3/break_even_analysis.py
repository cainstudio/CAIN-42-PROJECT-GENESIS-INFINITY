"""GENESIS V4 Experiment Four: break-even of learning.
Stdlib only; imports no CAIN code. Recomputes the economics of the learned prior from the two real
record files: the lineage (learning cost) and the swap raw rows (per-arm ops / solves).
usage: break_even_analysis.py LINEAGE_JSON HELDOUT_JSONL
Prints a JSON report. Primary tasks = all held-out tasks except the catalog twin (h10)."""
import sys, json

LINEAGE = json.load(open(sys.argv[1]))
rows = [json.loads(l) for l in open(sys.argv[2])]

H10 = "inf_h10_cross_up_p"
ARMS = ["I0", "I1", "SHUFFLE", "COMPUTE"]

learn_ops = LINEAGE["G0"]["learn_ops"]           # cost of producing P1 (the learning cost)
learn_inventions = LINEAGE["G0"]["inventions"]   # verified inventions made during that learning

cell = {}
for r in rows:
    cell[(r["arm"], r["seed"], r["task"])] = r

seeds_all = sorted({r["seed"] for r in rows})
tasks_all = sorted({r["task"] for r in rows if r["task"] != H10})
# only cells where every arm is present (complete grid); tolerate an in-progress run
grid = [(s, t) for s in seeds_all for t in tasks_all
        if all((a, s, t) in cell for a in ARMS)]
seeds = sorted({s for s, _ in grid})
tasks = sorted({t for _, t in grid})

def ops(arm): return sum(cell[(arm, s, t)]["ops"] for s, t in grid)
def solv(arm): return sum(1 for s, t in grid if cell[(arm, s, t)]["solved"])
def both_solved_ops(arm):
    return sum(cell[(arm, s, t)]["ops"] for s, t in grid
               if cell[(arm, s, t)]["solved"] and cell["I0", s, t]["solved"])

per_arm = {}
for a in ARMS:
    o, sv = ops(a), solv(a)
    per_arm[a] = dict(total_ops=o, solved=sv,
                      ops_per_verified_invention=round(o / sv, 1) if sv else None)

# search-efficiency delta: ops saved by I1 relative to I0 on cells BOTH solve (reach is matched)
saved = both_solved_ops("I0") - both_solved_ops("I1")
extra_reach = solv("I1") - solv("I0")

# break-even: learning cost amortized over k downstream rounds (each round = this 11-task held-out set)
# I1 pays learn_ops once, then per-round eval cost; I0 pays only per-round eval cost.
round_cost_I0 = ops("I0")
round_cost_I1 = ops("I1")
n_cells = len(seeds) * len(tasks)

break_even = []
for k in range(1, 11):
    cost_I0 = k * round_cost_I0
    cost_I1 = learn_ops + k * round_cost_I1
    eff_I0 = solv("I0") * k / cost_I0 if cost_I0 else 0
    eff_I1 = solv("I1") * k / cost_I1 if cost_I1 else 0
    break_even.append(dict(downstream_rounds=k,
                           cost_I0=cost_I0, cost_I1=cost_I1,
                           verified_per_1e6_ops_I0=round(eff_I0 * 1e6, 3),
                           verified_per_1e6_ops_I1=round(eff_I1 * 1e6, 3),
                           I1_beats_I0=eff_I1 > eff_I0))

k_be = next((b for b in break_even if b["I1_beats_I0"]), None)

res = dict(
    study="GENESIS-V4-EXP4-BREAK-EVEN",
    n_seeds=len(seeds), primary_tasks=tasks, n_cells=n_cells,
    status="PILOT" if n_cells < 220 else "FULL_HELDOUT_GRID",
    learning_cost_ops=learn_ops,
    learning_verified_inventions=learn_inventions,
    learning_cost_per_invention=round(learn_ops / learn_inventions, 1) if learn_inventions else None,
    per_arm=per_arm,
    search_efficiency_ops_saved_I1_vs_I0_on_both_solved=round(saved, 1),
    extra_reach_I1_vs_I0_solved=extra_reach,
    round_cost_I0=round_cost_I0, round_cost_I1=round_cost_I1,
    break_even_table=break_even,
    break_even_rounds=(k_be["downstream_rounds"] if k_be else None),
    break_even_conclusion=("I1 amortized cost per verified invention beats I0 after %d downstream rounds"
                           % k_be["downstream_rounds"] if k_be
                           else "I1 does NOT break even within 10 downstream rounds of this held-out set"),
    disclaimer=("Operations are the CAIN cost unit; wall-clock and monetary cost are separate and "
                "not estimated here. Learning cost is counted once and amortized over downstream use."),
)
json.dump(res, sys.stdout, indent=1)

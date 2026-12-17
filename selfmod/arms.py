"""SELFMOD-1 arms: the eight-arm control experiment with total-compute accounting.

Arms (from the design / mission):
  A  FROZEN        S0 (G0) unchanged.
  B  SELF_MOD      S0 -> S1 -> S2 -> S3 by improve() (diagnose->propose->test->accept).
  C  RANDOM_EDIT   same edit generator, random choice, same acceptance test.
  D  EXTRA_SEARCH  S0 with the self-mod arm's meta cost added as extra search ops.
  E  MEMORY_ONLY    S0 + the INF-1 learned prior (order only, no structural change).
  F  HAND          human-written positive control (disclosed, frozen before results).
  G  BEST_STATIC   best fixed strategy found by exhaustive dev search (frozen).
  H  SHUFFLED      SELF_MOD's accepted edits replaced by random edits of equal count.

Total-compute accounting: every arm is charged its full ops (search + gate checks +
failed candidates + all meta steps). The self-mod arm's meta cost M is added back to
EXTRA_SEARCH as extra per-cell search budget, so B and D have equal total compute.

The runner only ever imports the evaluation task set BY PATH; for the confirmatory run
that path is the sealed file (selfmod1_heldout.py), which this session must not read.
Development runs use the curriculum / already-used held-out sets.
"""
from __future__ import annotations

import json
import time
import hashlib
import random
import resource

from cain.ksr81r import domains as D

import strategy_lang as SL
import selfmod as SM


def _sha(p):
    return hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() if p else None


def load_task_ids(tasks_module, ids_attr):
    return list(getattr(tasks_module, ids_attr))


# ---------------------------------------------------------------------------
# Arm strategy construction (meta cost is returned and charged)
# ---------------------------------------------------------------------------

def build_arms(cfg):
    """Return {arm: {"strategy": S, "meta_ops": M, "prior": prior|None, "meta": {...}}}.

    cfg keys: dev_tasks (ids), diag_seeds, test_seeds, B_meta (per-task meta budget),
    gens, margin, rng_seed, lineage_json (INF-1 lineage for the MEMORY_ONLY prior),
    hand_strategy, best_static_strategy, best_static_meta_ops.
    """
    G0 = SL.G0_STRATEGY
    rng = random.Random(cfg["rng_seed"])
    arms = {}

    # A FROZEN
    arms["FROZEN"] = {"strategy": G0, "meta_ops": 0, "prior": None, "meta": {}}

    # B SELF_MOD
    chain, records = SM.lineage(G0, cfg["dev_tasks"], cfg["diag_seeds"], cfg["test_seeds"],
                                cfg["B_meta"], gens=cfg["gens"], rng=random.Random(cfg["rng_seed"]),
                                choice="best")
    M = sum(r["selfmod_ops"] for r in records)
    accepted = [r["edit"] for r in records if r["accepted"]]
    arms["SELF_MOD"] = {"strategy": chain[-1], "meta_ops": M, "prior": None,
                        "meta": {"chain": [SL_str(s) for s in chain], "records": records,
                                 "accepted_edits": accepted}}

    # C RANDOM_EDIT
    chain_c, records_c = SM.lineage(G0, cfg["dev_tasks"], cfg["diag_seeds"], cfg["test_seeds"],
                                    cfg["B_meta"], gens=cfg["gens"],
                                    rng=random.Random(cfg["rng_seed"] ^ 1), choice="random")
    M_c = sum(r["selfmod_ops"] for r in records_c)
    arms["RANDOM_EDIT"] = {"strategy": chain_c[-1], "meta_ops": M_c, "prior": None,
                           "meta": {"records": records_c}}

    # D EXTRA_SEARCH = FROZEN + M (self-mod cost) as extra budget; computed at run time.

    # E MEMORY_ONLY = G0 with learned prior (order only)
    prior = None
    if cfg.get("lineage_json"):
        L = json.load(open(cfg["lineage_json"]))
        prior = L["G2"]["prior"]  # strongest learned prior, order-only
    arms["MEMORY_ONLY"] = {"strategy": G0, "meta_ops": 0, "prior": prior,
                           "meta": {"prior": prior is not None}}

    # F HAND (human positive control, frozen)
    arms["HAND"] = {"strategy": cfg["hand_strategy"], "meta_ops": 0, "prior": None,
                    "meta": {"disclosed": "human-written, frozen before results"}}

    # G BEST_STATIC (exhaustive dev search, frozen)
    arms["BEST_STATIC"] = {"strategy": cfg["best_static_strategy"], "meta_ops": 0, "prior": None,
                           "meta": {"meta_ops": cfg.get("best_static_meta_ops", 0)}}

    # H SHUFFLED = SELF_MOD's accepted edits replaced by random edits of equal count
    n_accepted = len(arms["SELF_MOD"]["meta"]["accepted_edits"])
    edits = SM.propose_edits(G0)
    hrng = random.Random(cfg["rng_seed"] ^ 2)
    S_h = G0
    for _ in range(n_accepted):
        S_h = SM.apply_edit(S_h, hrng.choice(edits))
    arms["SHUFFLED"] = {"strategy": S_h, "meta_ops": 0, "prior": None,
                        "meta": {"n_random_edits": n_accepted}}

    return arms, M


def SL_str(S):
    return [[p.generator, p.order_key, p.prune_rule, p.budget_share,
             list(p.head_inits), list(p.head_emits)] for p in S]


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def run_eval(arms, M_selfmod, task_ids, seeds, B_search, out_jsonl):
    """Run every arm on task_ids x seeds. EXTRA_SEARCH gets M_selfmod spread as extra budget."""
    n_cells = len(seeds) * len(task_ids)
    extra_per_cell = int(M_selfmod / n_cells) if n_cells else 0

    done = set()
    try:
        for l in open(out_jsonl):
            r = json.loads(l)
            done.add((r["arm"], r["seed"], r["task"]))
    except FileNotFoundError:
        pass

    out = open(out_jsonl, "a")
    t0 = time.time()
    for seed in seeds:
        for tid in task_ids:
            task = D.build_task_instance(tid, seed, "selfmod1")
            for arm, a in arms.items():
                if (arm, seed, tid) in done:
                    continue
                if arm == "EXTRA_SEARCH":
                    continue  # handled below with higher budget
                B = B_search
                rng = None
                c0, w0 = time.process_time(), time.time()
                p, ops, st = SL.run_strategy(a["strategy"], task, B, prior=a["prior"], rng=rng)
                out.write(json.dumps({"arm": arm, "seed": seed, "task": tid,
                                      "solved": st == "solved", "status": st, "ops": ops,
                                      "cpu_s": round(time.process_time() - c0, 3),
                                      "wall_s": round(time.time() - w0, 3),
                                      "program_sha256": _sha(p)}) + "\n")
            # D EXTRA_SEARCH: frozen G0 with extra search budget
            if ("EXTRA_SEARCH", seed, tid) not in done:
                c0, w0 = time.process_time(), time.time()
                p, ops, st = SL.run_strategy(arms["FROZEN"]["strategy"], task,
                                             B_search + extra_per_cell)
                out.write(json.dumps({"arm": "EXTRA_SEARCH", "seed": seed, "task": tid,
                                      "solved": st == "solved", "status": st, "ops": ops,
                                      "cpu_s": round(time.process_time() - c0, 3),
                                      "wall_s": round(time.time() - w0, 3),
                                      "program_sha256": _sha(p)}) + "\n")
        out.flush()
    out.close()
    print("wall_s", round(time.time() - t0, 1),
          "PEAK_RSS_KB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    print("arms.py: import and call build_arms() / run_eval().")

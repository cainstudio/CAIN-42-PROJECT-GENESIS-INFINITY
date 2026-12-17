"""SELFMOD-1 driver. usage:
  run_selmod1.py build RERUN SEALED_TASKS.py LINEAGE_JSON OUT_JSONL ARMS_META.json
  run_selmod1.py eval   RERUN SEALED_TASKS.py ARMS_META.json OUT_JSONL B_SEARCH SEEDS.txt

build: register sealed SPECS (imported BY PATH, never inspected), define HAND/BEST_STATIC,
run the self-modification rounds, write ARMS_META.json (locked strategy hashes + meta ops).
eval:  run the eight arms on the sealed held-out set, append rows to OUT_JSONL.

The sealed tasks are imported by path only. This session must not read their function logic.
"""
import sys, json, random, importlib.util, hashlib, time

sys.path.insert(0, __file__.rsplit("/", 1)[0])

from cain.ksr81r import domains as D
import strategy_lang as SL
import selfmod as SM
import arms as AR


def setup_rerun(rerun):
    sys.path.insert(0, rerun)


def load_sealed(path):
    spec = importlib.util.spec_from_file_location("selfmod1_heldout", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for s in m.SPECS:
        D.TASKS_BY_ID[s["id"]] = s
    return [s["id"] for s in m.SPECS]


def strategy_sha(S):
    return hashlib.sha256(json.dumps(AR.SL_str(S), sort_keys=True).encode()).hexdigest()


HAND_STRATEGY = [
    SL.Phase("diff_pairs", 3, 1.0, "size", "dedup"),
    SL.Phase("single_stage", 2, 1.0, "size", "dedup"),
    SL.Phase("pipe_chain", 3, 1.0, "size", "dedup"),
]

BEST_STATIC_CANDIDATES = {
    "g0": SL.G0_STRATEGY,
    "size": [SL.Phase("single_stage", 2, 1.0, "size", "dedup"),
             SL.Phase("diff_pairs", 3, 1.0, "size", "dedup")],
    "diff_first": [SL.Phase("diff_pairs", 3, 1.0, "index", "dedup"),
                   SL.Phase("single_stage", 2, 1.0, "index", "dedup")],
    "single_only": [SL.Phase("single_stage", 2, 1.0, "index", "dedup")],
    "diff_only": [SL.Phase("diff_pairs", 3, 1.0, "index", "dedup")],
    "pipe": [SL.Phase("single_stage", 2, 1.0, "index", "dedup"),
             SL.Phase("pipe_chain", 3, 1.0, "index", "dedup")],
    "kind": [SL.Phase("single_stage", 2, 1.0, "kind", "dedup"),
             SL.Phase("diff_pairs", 3, 1.0, "kind", "dedup")],
}


def build(args):
    rerun, sealed, lineage_json, out_jsonl, meta_out = args
    setup_rerun(rerun)
    task_ids = load_sealed(sealed)
    print("sealed tasks:", len(task_ids))

    dev_tasks = SM.default_dev_tasks()
    cfg = dict(
        dev_tasks=dev_tasks,
        diag_seeds=[600001] * len(dev_tasks),
        test_seeds=[600101] * len(dev_tasks),
        B_meta=30000,
        gens=3,
        margin=1,
        rng_seed=20261217,
        lineage_json=lineage_json if lineage_json != "NONE" else None,
        hand_strategy=HAND_STRATEGY,
        best_static_strategy=SL.G0_STRATEGY,
        best_static_meta_ops=0,
    )
    # BEST_STATIC: exhaustive dev search over a fixed candidate set (frozen)
    best = None
    for name, S in BEST_STATIC_CANDIDATES.items():
        sc, o, _ = SM.score_strategy(S, dev_tasks, [600001] * len(dev_tasks), 30000)
        if best is None or sc > best[0] or (sc == best[0] and o < best[1]):
            best = (sc, o, name, S)
    cfg["best_static_strategy"] = best[3]
    cfg["best_static_meta_ops"] = best[1]
    print("BEST_STATIC:", best[2], "dev solve", best[0])

    arms, M = AR.build_arms(cfg)
    meta = {
        "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sealed_tasks": task_ids,
        "B_search": 60000,
        "B_meta": 30000,
        "gens": 3,
        "seeds_file": "seeds.txt",
        "hand_strategy": AR.SL_str(HAND_STRATEGY),
        "best_static": {"name": best[2], "dev_solve": best[0], "dev_ops": best[1]},
        "arms": {},
    }
    for name, a in arms.items():
        meta["arms"][name] = {
            "strategy": AR.SL_str(a["strategy"]),
            "strategy_sha256": strategy_sha(a["strategy"]),
            "meta_ops": a["meta_ops"],
            "prior": a["prior"] is not None,
        }
    meta["selfmod_meta_ops"] = M
    sm_meta = arms["SELF_MOD"]["meta"]
    meta["selfmod_records"] = [
        {"round": i, "accepted": r["accepted"], "edit": AR.SL_str([r["edit"]]) if r["edit"] else None,
         "parent_test_solved": r["parent_test_solved"], "child_test_solved": r["child_test_solved"],
         "selfmod_ops": r["selfmod_ops"], "tested": r["tested"]}
        for i, r in enumerate(sm_meta["records"])
    ]
    json.dump(meta, open(meta_out, "w"), indent=1)
    print("wrote", meta_out)
    print("SELF_MOD meta_ops:", M)
    print("accepted edits:", [r["edit"] for r in sm_meta["records"] if r["accepted"]])


def eval_(args):
    rerun, sealed, meta_path, out_jsonl, B_search, seeds_file = args
    setup_rerun(rerun)
    task_ids = load_sealed(sealed)
    meta = json.load(open(meta_path))
    seeds = [int(x) for x in open(seeds_file).read().split()]

    # reconstruct strategies from meta
    from dataclasses import replace
    def phase_from(p):
        return SL.Phase(p[0], 2 if p[0] not in ("diff_pairs", "pipe_chain", "sum_pairs", "map_then_scan") else 3,
                        p[3], p[1], p[2], tuple(p[4]), tuple(p[5]))
    arms = {}
    for name, a in meta["arms"].items():
        arms[name] = {"strategy": [phase_from(p) for p in a["strategy"]],
                      "meta_ops": a["meta_ops"], "prior": None}
    # MEMORY_ONLY prior (order-only); currently None in INF-1 lineage
    if meta["arms"]["MEMORY_ONLY"]["prior"]:
        arms["MEMORY_ONLY"]["prior"] = json.load(open(meta.get("lineage_json", "/dev/null")))
    M = meta["selfmod_meta_ops"]

    # rebuild prior for MEMORY_ONLY if a lineage file is configured (order-only)
    AR.run_eval(arms, M, task_ids, seeds, int(B_search), out_jsonl)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(sys.argv[2:])
    elif cmd == "eval":
        eval_(sys.argv[2:])
    else:
        sys.exit(__doc__)

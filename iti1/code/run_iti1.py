"""ITI-1 runner.

  build  : for one lineage seed, builds every arm's improvement machinery using DEVELOPMENT tasks only
           (41 tasks: 30 non-graph KSR-81R + INF-1's 11 primary). Never touches the sealed set.
  eval   : imports the sealed held-out module BY PATH (python3 -B) and runs every frozen strategy
           produced by build on it. Writes one JSONL row per (lineage, arm, task, eval_seed).

usage:
  run_iti1.py build RERUN LINEAGE_SEED OUT_DIR [--pilot]
  run_iti1.py eval  RERUN SEALED_PY BUILD_DIR SEEDS_FILE OUT_JSONL
"""
from __future__ import annotations
import sys, os, json, time, copy, random, hashlib, resource
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CFG = {
    "B_DEV": 20000,           # inventor budget per development instance
    "N_INST": 20,             # instances per proposal split and per acceptance split
    "ROUND_CAP": 3_000_000,   # ops cap for one improve() round (identical for every machinery)
    "META_CANDS": 2,          # meta-edit candidates per generation
    "META_ROUND_CAP": 1_500_000,  # ops cap of each improve() run used to judge a meta candidate
    "N_JUDGE": 20,            # instances used to judge what a meta candidate produced
    "GENS": 4,
    "B_EVAL": 30000,          # inventor budget per held-out instance
}


def dev_tasks(D, RN):
    import inf1_tasks  # noqa: registers INF-1 tasks (copy of inf1/heldout_tasks.py, sha256 2faf061e)
    ks = [t for t, v in D.TASKS_BY_ID.items() if v["domain"] != "graph" and not t.startswith("inf_")]
    inf = [t for t in D.TASKS_BY_ID if t.startswith("inf_") and t != "inf_h10_cross_up_p"]
    return sorted(ks) + sorted(inf)


def sh(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()


class Ctx:
    def __init__(self, D, ST, tasks, lineage_seed, log):
        self.D, self.ST, self.tasks, self.L, self.log = D, ST, tasks, lineage_seed, log
        self.ops = 0           # every op spent by this machinery, all levels
        self.cpu0 = time.process_time()
        self.ctr = 0

    def instances(self, role: str, n: int):
        """Fresh development instances: distinct seed block per (lineage, role, counter)."""
        self.ctr += 1
        key = f"iti1|{self.L}|{role}|{self.ctr}"
        rng = random.Random(key)
        base = int(hashlib.sha256(key.encode()).hexdigest()[:12], 16) * 1000   # distinct block per (lineage, role, counter)
        return [(rng.choice(self.tasks), base + i) for i in range(n)]

    def run_seq(self, S, inst, B, prior=None):
        """Online: the strategy searches each instance in order and learns after each one."""
        sol, ops = 0, 0
        for tid, seed in inst:
            task = self.D.build_task_instance(tid, seed, "iti1_dev")
            p, o, st, ph = self.ST.invent(S, task, B, prior)
            prior = self.ST.learn(S, prior, [{"prog": p, "ops": o, "phase": ph, "budget": B}])
            sol += p is not None; ops += o
        self.ops += ops
        return {"solve": sol / len(inst), "ops": ops, "score": sol + 0.25 * (1 - ops / (len(inst) * B)), "prior": prior}


def improve(ctx: Ctx, S, M, hist, rng, cap, tag, itag=None):
    """itag names the instance stream; machineries compared on common random numbers share it."""
    import meta as MT
    start = ctx.ops
    prop = ctx.instances(f"prop:{itag or tag}", CFG["N_INST"])
    acc = ctx.instances(f"acc:{itag or tag}", CFG["N_INST"])
    cur = S
    cur_p = ctx.run_seq(cur, prop, CFG["B_DEV"])
    cur_a = None
    accepted, pool = [], []
    n_none = 0
    for i in range(M["n_props"]):
        if ctx.ops - start > cap:
            break
        pr = MT.propose(cur, M, hist, rng)
        if pr is None:
            n_none += 1
            if n_none >= 10000:          # guard for the uncapped one-shot arm: no applicable edit left
                break
            continue
        n_none = 0
        child, edits = pr
        cp = ctx.run_seq(child, prop, CFG["B_DEV"])
        gain = cp["score"] - cur_p["score"]
        if gain > 0 and edits[0][0] != "macro":
            pool.append(edits); hist.setdefault("_pool", []).append(edits)
        for e in edits:
            h = hist.setdefault(e[0], [0.0, 0])
            h[0] += gain / len(edits); h[1] += 1
        rec = {"tag": tag, "lineage": ctx.L, "parent": ST_hash(cur), "edits": edits, "child": ST_hash(child),
               "predicted": "gain>0 on proposal split", "prop_gain": round(gain, 4), "ops_so_far": ctx.ops - start}
        if gain > 0:
            if cur_a is None:
                cur_a = ctx.run_seq(cur, acc, CFG["B_DEV"])
            ca = ctx.run_seq(child, acc, CFG["B_DEV"])
            rec["acc_gain"] = round(ca["solve"] - cur_a["solve"], 4)
            ok = ca["solve"] - cur_a["solve"] >= M["margin"] and ca["score"] > cur_a["score"]
            rec["accepted"] = ok
            if ok:
                accepted.append(edits)
                if M["greedy_chain"]:
                    cur, cur_p, cur_a = child, cp, ca
                else:
                    cur = child
        else:
            rec["accepted"] = False
        rec["ops_total_round"] = ctx.ops - start
        ctx.log.write(json.dumps(rec) + "\n"); ctx.log.flush()
    # operator invention: compose positive edit lists from this lineage's history into new operators
    cands = MT.macro_candidates(hist.get("_pool", []), rng, M.get("invent_ops", 0))
    for mac in cands:
        if ctx.ops - start > cap:
            break
        child = MT.apply_macro(cur, mac)
        rec = {"tag": tag, "lineage": ctx.L, "operator_invention": mac["name"], "edits": mac["edits"], "parent": ST_hash(cur)}
        if child is None:
            rec.update(result="not applicable", accepted=False)
        else:
            if cur_a is None:
                cur_a = ctx.run_seq(cur, acc, CFG["B_DEV"])
            ca = ctx.run_seq(child, acc, CFG["B_DEV"])
            mac["gain"] = round(ca["score"] - cur_a["score"], 4)
            ok = ca["solve"] - cur_a["solve"] >= M["margin"] and ca["score"] > cur_a["score"]
            rec.update(acc_gain=mac["gain"], accepted=ok)
            if ok:
                M.setdefault("macros", []).append(mac)       # the new operator is inherited with M
                accepted.append([("macro", mac["name"])])
                cur, cur_a = child, ca
        rec["ops_total_round"] = ctx.ops - start
        ctx.log.write(json.dumps(rec) + "\n"); ctx.log.flush()
    return cur, accepted, ctx.ops - start


def ST_hash(S):
    import strategy as ST
    return ST.shash(S)[:16]


def improve_meta(ctx, S, M, hist, rng, tag):
    """Second order: judge each candidate M' by what improve(S, M') produces, against improve(S, M),
    on the same instances (common random numbers). Accept M' only if its product is better."""
    import meta as MT
    judge = ctx.instances(f"judge:{tag}", CFG["N_JUDGE"])
    base_ctr = ctx.ctr

    def product_score(Mx, k):
        ctx.ctr = base_ctr + 100 * k          # same proposal/acceptance instances for every candidate
        out, _, _ = improve(ctx, S, copy.deepcopy(Mx), copy.deepcopy(hist), random.Random(f"{tag}|crn"), CFG["META_ROUND_CAP"], f"{tag}:m{k}", itag=f"{tag}:crn")
        return ctx.run_seq(out, judge, CFG["B_DEV"])["score"]

    best_M, best = M, product_score(M, 0)
    log = []
    for c in range(CFG["META_CANDS"]):
        e = MT.random_meta_edit(rng)
        Mc = MT.apply_meta_edit(best_M, e)
        if Mc is None:
            continue
        sc = product_score(Mc, c + 1)
        ok = sc > best
        log.append({"meta_edit": e, "score": sc, "vs": best, "accepted": ok})
        if ok:
            best_M, best = Mc, sc
    ctx.ctr = base_ctr + 1000
    ctx.log.write(json.dumps({"tag": tag, "lineage": ctx.L, "meta_round": log, "M_out": best_M}) + "\n"); ctx.log.flush()
    return best_M


def build(rerun, L, out, pilot=False, smoke=False):
    sys.path.insert(0, rerun)
    from cain.ksr81r import domains as D
    from cain.meta_v3 import runner as RN
    import strategy as ST, meta as MT
    if pilot:
        CFG.update(N_INST=8, ROUND_CAP=600_000, META_ROUND_CAP=300_000, N_JUDGE=8, GENS=2)
    if smoke:                            # engineering check only: every arm executes; never used for any estimate
        CFG.update(N_INST=3, B_DEV=4000, ROUND_CAP=60_000, META_ROUND_CAP=30_000, N_JUDGE=3, GENS=2)
    tasks = dev_tasks(D, RN)
    os.makedirs(out, exist_ok=True)
    res = {"lineage": L, "cfg": CFG, "dev_tasks": tasks, "arms": {}}
    t0 = time.time()

    def arm(name, fn):
        log = open(os.path.join(out, f"log_{name}.jsonl"), "w")
        ctx = Ctx(D, ST, tasks, L, log)
        c0 = time.process_time()
        r = fn(ctx)
        r.update(meta_ops=ctx.ops, cpu_s=round(time.process_time() - c0, 1))
        res["arms"][name] = r
        log.close()
        print(json.dumps({"arm": name, "lineage": L, "meta_ops": ctx.ops, "cpu_s": r["cpu_s"], "t": round(time.time() - t0)}), flush=True)
        json.dump(res, open(os.path.join(out, "build.json"), "w"), indent=1, sort_keys=True)

    def full(ctx, history=True, kfix=None, meta_on=True):
        S, M, hist = copy.deepcopy(ST.G0), copy.deepcopy(MT.M0), {}
        rng = random.Random(f"iti1|{L}|full|{history}|{kfix}|{meta_on}")
        gens = [{"S": S, "M": M}]
        for g in range(1, CFG["GENS"] + 1):
            S, acc, _ = improve(ctx, S, M, hist, rng, CFG["ROUND_CAP"], f"G{g}")
            if meta_on:
                M = improve_meta(ctx, gens[-1]["S"], M, hist, rng, f"G{g}meta")
                if not history: M["proposer"] = "uniform"
                if kfix: M["k_max"] = kfix
            gens.append({"S": S, "M": M, "accepted": acc, "ops_cum": ctx.ops})
        return {"gens": gens}

    # E: full recursive (S and M both editable; history-guided proposals available)
    arm("E_FULL", lambda c: full(c))
    # D: self-modifying S only (M frozen at M0)
    arm("D_SELF_S", lambda c: full(c, meta_on=False))
    # ablations of E
    arm("ABL_NO_HISTORY", lambda c: full(c, history=False))
    arm("ABL_K1", lambda c: full(c, kfix=1))
    E = res["arms"]["E_FULL"]
    n_acc = sum(len(g.get("accepted", [])) for g in E["gens"][1:])
    # RANDOM_MOD (plan v4, after review 0aa395 B1): a fixed number of edit opportunities equal to E's own,
    # i.e. per generation g, as many random atomic edits as the S proposals E evaluated in its own round "G<g>"
    # contained (macro/operator-invention rows excluded); applied in order with no selection.
    e_rows = [json.loads(l) for l in open(os.path.join(out, "log_E_FULL.jsonl"))]
    def rnd(ctx):
        rng = random.Random(f"iti1|{L}|random"); S = copy.deepcopy(ST.G0); per_gen = []
        for g in range(1, CFG["GENS"] + 1):
            k = sum(len(r["edits"]) for r in e_rows
                    if r.get("tag") == f"G{g}" and "edits" in r and "operator_invention" not in r)
            n = tries = 0
            while n < k and tries < 1000 * max(1, k):
                tries += 1
                c = MT.apply_edit(S, MT.random_edit(S, rng, rng.choice(MT.EDIT_TYPES)))
                if c is not None: S, n = c, n + 1
            per_gen.append({"opportunities": k, "applied": n})
        return {"S": S, "per_gen": per_gen, "n_edits": sum(x["applied"] for x in per_gen)}
    arm("C_RANDOM_MOD", rnd)
    # SHUFFLED_MOD: same edit TYPES as E accepted, contents re-drawn at random
    def shuf(ctx):
        rng = random.Random(f"iti1|{L}|shuffled"); S = copy.deepcopy(ST.G0)
        for g in E["gens"][1:]:
            for edits in g.get("accepted", []):
                for e in edits:
                    t = e[0] if e[0] in MT.EDIT_TYPES else rng.choice(MT.EDIT_TYPES)   # macros: random type
                    for _ in range(20):
                        c = MT.apply_edit(S, MT.random_edit(S, rng, t))
                        if c is not None: S = c; break
        return {"S": S}
    arm("ABL_SHUFFLED_MOD", shuf)
    # B: prior-only: S0 practises on fresh dev instances with E's total meta ops; its learned prior is carried
    def prior_only(ctx):
        prior = None; S = ST.G0
        while ctx.ops < E["meta_ops"]:
            r = ctx.run_seq(S, ctx.instances("practice", CFG["N_INST"]), CFG["B_DEV"], prior); prior = r["prior"]
        return {"S": S, "prior": prior}
    arm("B_PRIOR_ONLY", prior_only)
    # second-order test: improve(S0, M) for M0 and for E's final M, same cap, same fresh instances
    def m_swap(ctx):
        out = {}
        for nm, Mx in (("M0", MT.M0), ("M_E_final", E["gens"][-1]["M"]), ("M_E_G1", E["gens"][1]["M"])):
            ctx.ctr = 5000
            S, acc, ops = improve(ctx, copy.deepcopy(ST.G0), copy.deepcopy(Mx), {}, random.Random(f"iti1|{L}|swap"), CFG["ROUND_CAP"], f"swap:{nm}", itag="swap")
            out[nm] = {"S": S, "accepted": acc, "ops": ops}
        return out
    arm("SWAP_M", m_swap)
    # ONE_SHOT_POOLED (plan v4, review 0aa395 B2): one improve() round from S0 with M0's rules, no proposal-count
    # limit, stopped only by an ops cap equal to E's total ops for this lineage (pooled compute, no generations).
    def one_shot(ctx):
        M1 = copy.deepcopy(MT.M0); M1["n_props"] = 10 ** 9
        S, acc, ops = improve(ctx, copy.deepcopy(ST.G0), M1, {}, random.Random(f"iti1|{L}|oneshot"), E["meta_ops"], "oneshot")
        return {"S": S, "accepted": acc, "ops": ops}
    arm("ONE_SHOT_POOLED", one_shot)
    res["wall_s"] = round(time.time() - t0)
    res["peak_rss_kb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    json.dump(res, open(os.path.join(out, "build.json"), "w"), indent=1, sort_keys=True)
    print("BUILD_DONE", L, res["wall_s"], flush=True)


def frozen_strategies(build_json, ST, HAND):
    """Every strategy evaluated on the held-out set, keyed by arm label."""
    b = json.load(open(build_json)); A = b["arms"]; out = {}
    out["A_FROZEN"] = (ST.G0, None)
    out["F_HAND"] = (HAND, None)
    for g, gen in enumerate(A["E_FULL"]["gens"]):
        out[f"E_FULL_G{g}"] = (gen["S"], None)
    out["D_SELF_S_G%d" % (len(A["D_SELF_S"]["gens"]) - 1)] = (A["D_SELF_S"]["gens"][-1]["S"], None)
    out["D_SELF_S_G1"] = (A["D_SELF_S"]["gens"][1]["S"], None)
    out["ABL_NO_HISTORY_G%d" % (len(A["ABL_NO_HISTORY"]["gens"]) - 1)] = (A["ABL_NO_HISTORY"]["gens"][-1]["S"], None)
    out["ABL_K1_G%d" % (len(A["ABL_K1"]["gens"]) - 1)] = (A["ABL_K1"]["gens"][-1]["S"], None)
    out["C_RANDOM_MOD"] = (A["C_RANDOM_MOD"]["S"], None)
    out["ABL_SHUFFLED_MOD"] = (A["ABL_SHUFFLED_MOD"]["S"], None)
    out["B_PRIOR_ONLY"] = (ST.G0, A["B_PRIOR_ONLY"]["prior"])
    out["ONE_SHOT_POOLED"] = (A["ONE_SHOT_POOLED"]["S"], None)
    for nm in ("M0", "M_E_G1", "M_E_final"):
        out[f"SWAP_{nm}"] = (A["SWAP_M"][nm]["S"], None)
    return out, A["E_FULL"]["meta_ops"], b["lineage"]


HAND = {  # F: human-designed (by Claude, from the exploratory dev scan only), frozen before any held-out run
    "phases": ["direct", "head", "pipe_abs", "maxzx", "diff"],
    "shares": [1.0, 1.0, 0.6, 0.6, 1.0],
    "inits": ["const_0", "first_x", "const_1", "neg_inf"],
    "emits": ["last", "max_vec", "min_vec", "sum_vec"],
    "prune": {"drop_const": True, "drop_identity": False},
    "order": "prior",
    "learn": {"rule": "cost", "fail_penalty": 0.0, "decay": 1.0, "phase_credit": True},
}


def evaluate(rerun, sealed_py, build_dirs, seeds_file, out_jsonl):
    sys.path.insert(0, rerun)
    import importlib.util
    from cain.ksr81r import domains as D
    import strategy as ST
    if sealed_py == "DEV":                            # pilot only: development tasks, distinct instance role
        T, inst_role = dev_tasks(D, None), "iti1_deveval"
    else:
        spec = importlib.util.spec_from_file_location("iti1_sealed", sealed_py)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        T = [s["id"] for s in mod.SPECS]             # ids derived from SPECS (no IDS attribute assumed)
        for s in mod.SPECS:
            D.TASKS_BY_ID.setdefault(s["id"], s)
        inst_role = "iti1_heldout"
    assert all(t in D.TASKS_BY_ID for t in T)
    seeds = [int(x) for x in open(seeds_file).read().split()]
    # No resume (b5544a fix, 18 Dec): a resumed run would skip cells without rebuilding the online prior.
    if os.path.exists(out_jsonl):
        sys.exit("refusing to append: %s exists; an interrupted run is restarted from scratch" % out_jsonl)
    out = open(out_jsonl, "w")
    for bd in build_dirs:
        strats, e_ops, L = frozen_strategies(os.path.join(bd, "build.json"), ST, HAND)
        extra = e_ops // (len(T) * len(seeds))
        strats["G_EXTRA_SEARCH"] = (ST.G0, None)
        for arm, (S, prior0) in strats.items():
            B = CFG["B_EVAL"] + (extra if arm == "G_EXTRA_SEARCH" else 0)
            for sd in seeds:
                order = sorted(T, key=lambda t: hashlib.sha256(f"{sd}|{t}".encode()).hexdigest())
                prior = copy.deepcopy(prior0)
                for t in order:
                    task = D.build_task_instance(t, sd, inst_role)
                    c0 = time.process_time()
                    p, o, st, ph = ST.invent(S, task, B, prior)
                    prior = ST.learn(S, prior, [{"prog": p, "ops": o, "phase": ph, "budget": B}])
                    out.write(json.dumps({"lineage": L, "arm": arm, "seed": sd, "task": t, "solved": p is not None,
                                          "status": st, "ops": o, "budget": B, "phase": ph, "strategy": ST.shash(S)[:16],
                                          "cpu_s": round(time.process_time() - c0, 3),
                                          "program_sha256": sh(p) if p else None,
                                          "program": p if p else None}) + "\n")
                out.flush()
    print("EVAL_DONE", "PEAK_RSS_KB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(sys.argv[2], int(sys.argv[3]), sys.argv[4], pilot="--pilot" in sys.argv, smoke="--smoke" in sys.argv)
    elif sys.argv[1] == "eval":
        evaluate(sys.argv[2], sys.argv[3], sys.argv[4].split(","), sys.argv[5], sys.argv[6])

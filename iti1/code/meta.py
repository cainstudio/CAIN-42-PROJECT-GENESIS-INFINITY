"""ITI-1 meta-improver: the machinery that improves the improvement machinery.

A generation is G = (S, M):
  S  the inventor's strategy (strategy.py): how it searches and how it learns,
  M  the meta-strategy (this file): how S is changed — and, from generation 1 on, how M itself is changed.

improve(S, M, ...) proposes edits to S, tests them on development tasks with fresh seeds, and
accepts an edit only if it beats S on a separate acceptance split by M's margin. Every proposal is
logged (parent, edits, reason, predicted effect, measured effect, cost, accept/reject).

M is itself an editable JSON object:
  n_props      : proposals per round
  k_max        : largest number of atomic edits combined in one proposal (coordination)
  margin       : solve-rate margin an edit must clear on the acceptance split
  proposer     : "uniform" (each atomic-edit type equally likely) or "history" (edit types weighted
                 by their past measured gains in this lineage's own history: the history mechanism)
  hist_temp    : temperature of the history weighting
  greedy_chain : if True, accepted edits are kept and the next proposals build on them within a round
"""
from __future__ import annotations
import copy, json, math, random
import strategy as ST

M0 = {"n_props": 8, "k_max": 1, "margin": 0.02, "proposer": "uniform", "hist_temp": 1.0, "greedy_chain": True}

SHARE_VALUES = (0.25, 0.5, 0.75, 1.0)
EDIT_TYPES = ("add_phase", "remove_phase", "swap_phases", "set_share", "toggle_init", "toggle_emit",
              "toggle_prune", "set_order", "set_learn_rule", "set_fail_penalty", "set_decay", "toggle_phase_credit")
META_EDIT_TYPES = ("set_n_props", "set_k_max", "set_margin", "set_proposer", "set_hist_temp", "toggle_greedy")


def mhash(M):
    return ST.shash(M)


# ------------------------------------------------------------------ atomic edits on S
def apply_edit(S: dict, e: tuple) -> dict | None:
    s = copy.deepcopy(S)
    t = e[0]
    try:
        if t == "add_phase":
            _, g, pos = e
            if g in s["phases"]:
                return None
            s["phases"].insert(pos, g); s["shares"].insert(pos, 1.0)
        elif t == "remove_phase":
            _, i = e
            if len(s["phases"]) <= 1:
                return None
            s["phases"].pop(i); s["shares"].pop(i)
        elif t == "swap_phases":
            _, i = e
            s["phases"][i], s["phases"][i + 1] = s["phases"][i + 1], s["phases"][i]
            s["shares"][i], s["shares"][i + 1] = s["shares"][i + 1], s["shares"][i]
        elif t == "set_share":
            _, i, v = e
            if s["shares"][i] == v:
                return None
            s["shares"][i] = v
        elif t == "toggle_init":
            _, v = e
            s["inits"] = [x for x in s["inits"] if x != v] if v in s["inits"] else s["inits"] + [v]
        elif t == "toggle_emit":
            _, v = e
            s["emits"] = [x for x in s["emits"] if x != v] if v in s["emits"] else s["emits"] + [v]
        elif t == "toggle_prune":
            _, k = e
            s["prune"][k] = not s["prune"][k]
        elif t == "set_order":
            _, v = e
            if s["order"] == v:
                return None
            s["order"] = v
        elif t == "set_learn_rule":
            _, v = e
            if s["learn"]["rule"] == v:
                return None
            s["learn"]["rule"] = v
        elif t == "set_fail_penalty":
            _, v = e
            if s["learn"]["fail_penalty"] == v:
                return None
            s["learn"]["fail_penalty"] = v
        elif t == "set_decay":
            _, v = e
            if s["learn"]["decay"] == v:
                return None
            s["learn"]["decay"] = v
        elif t == "toggle_phase_credit":
            s["learn"]["phase_credit"] = not s["learn"]["phase_credit"]
        ST.validate(s)
        return s
    except (AssertionError, IndexError):
        return None


def random_edit(S: dict, rng: random.Random, etype: str) -> tuple:
    n = len(S["phases"])
    if etype == "add_phase":
        return ("add_phase", rng.choice(ST.GENERATORS), rng.randrange(n + 1))
    if etype == "remove_phase":
        return ("remove_phase", rng.randrange(n))
    if etype == "swap_phases":
        return ("swap_phases", rng.randrange(max(1, n - 1)))
    if etype == "set_share":
        return ("set_share", rng.randrange(n), rng.choice(SHARE_VALUES))
    if etype == "toggle_init":
        return ("toggle_init", rng.choice(ST.ALL_INITS))
    if etype == "toggle_emit":
        return ("toggle_emit", rng.choice(ST.ALL_EMITS))
    if etype == "toggle_prune":
        return ("toggle_prune", rng.choice(("drop_const", "drop_identity")))
    if etype == "set_order":
        return ("set_order", rng.choice(("prior", "enum")))
    if etype == "set_learn_rule":
        return ("set_learn_rule", rng.choice(("count", "cost", "none")))
    if etype == "set_fail_penalty":
        return ("set_fail_penalty", rng.choice((0.0, 0.5, 1.0)))
    if etype == "set_decay":
        return ("set_decay", rng.choice((1.0, 0.9, 0.5)))
    if etype == "toggle_phase_credit":
        return ("toggle_phase_credit",)
    raise ValueError(etype)


def pick_type(M: dict, hist: dict, rng: random.Random, types=EDIT_TYPES) -> str:
    if M["proposer"] == "uniform" or not hist:
        return rng.choice(types)
    # history: weight = exp(mean measured gain of that edit type / temp); unseen types get the mean weight
    means = {t: (hist[t][0] / hist[t][1]) for t in types if t in hist and hist[t][1] > 0}
    base = sum(means.values()) / len(means) if means else 0.0
    w = [math.exp((means.get(t, base)) / max(1e-6, M["hist_temp"]) * 20.0) for t in types]
    x = rng.random() * sum(w)
    for t, wi in zip(types, w):
        x -= wi
        if x <= 0:
            return t
    return types[-1]


def propose(S: dict, M: dict, hist: dict, rng: random.Random):
    """One proposal: 1..k_max atomic edits combined (coordinated). Returns (child S, edit list) or None."""
    k = rng.randint(1, M["k_max"])
    s, edits = S, []
    for _ in range(k * 4):
        if len(edits) == k:
            break
        e = random_edit(s, rng, pick_type(M, hist, rng))
        c = apply_edit(s, e)
        if c is not None and ST.shash(c) != ST.shash(s):
            s, edits = c, edits + [e]
    return (s, edits) if edits else None


# ------------------------------------------------------------------ atomic edits on M (self-modification of the meta level)
def apply_meta_edit(M: dict, e: tuple) -> dict | None:
    m = copy.deepcopy(M)
    t, v = e[0], (e[1] if len(e) > 1 else None)
    if t == "set_n_props": m["n_props"] = v
    elif t == "set_k_max": m["k_max"] = v
    elif t == "set_margin": m["margin"] = v
    elif t == "set_proposer": m["proposer"] = v
    elif t == "set_hist_temp": m["hist_temp"] = v
    elif t == "toggle_greedy": m["greedy_chain"] = not m["greedy_chain"]
    return None if mhash(m) == mhash(M) else m


_BASE_META_EDIT_TYPES = META_EDIT_TYPES


def random_meta_edit(rng: random.Random, t: str | None = None) -> tuple:
    t = t or rng.choice(_BASE_META_EDIT_TYPES)
    return {"set_n_props": lambda: ("set_n_props", rng.choice((4, 8, 12))),
            "set_k_max": lambda: ("set_k_max", rng.choice((1, 2, 3, 4))),
            "set_margin": lambda: ("set_margin", rng.choice((0.0, 0.02, 0.05))),
            "set_proposer": lambda: ("set_proposer", rng.choice(("uniform", "history"))),
            "set_hist_temp": lambda: ("set_hist_temp", rng.choice((0.5, 1.0, 2.0))),
            "toggle_greedy": lambda: ("toggle_greedy",)}[t]()


# ------------------------------------------------------------------ operator invention (mandate Phase 2)
# M["macros"]: invented edit operators. Each is {"name", "edits": [atomic edit, ...], "uses", "gain"}.
# A macro is proposed from edit lists that showed a positive proposal-split gain in this lineage's
# history (pairs of them, concatenated), implemented as an executable operator, tested on fresh
# instances, and kept only if it beats the parent on the acceptance split. Rejected macros are logged.
# Honest limit: a macro is a composition of the language's atomic edits, not new generator code.
M0["macros"] = []
M0["macro_rate"] = 0.0          # probability a proposal uses an invented macro (editable at meta level)
M0["invent_ops"] = 0            # macro candidates tested per round (editable at meta level; 0 = off in G0)
META_EDIT_TYPES = META_EDIT_TYPES + ("set_macro_rate", "set_invent_ops")


def apply_macro(S: dict, macro: dict):
    s = S
    for e in macro["edits"]:
        c = apply_edit(s, tuple(e))
        if c is None:
            return None
        s = c
    return s if ST.shash(s) != ST.shash(S) else None


def macro_candidates(pool: list, rng: random.Random, n: int) -> list:
    """pool: edit lists with positive measured gain. New operator = two of them composed."""
    if len(pool) < 2 or n <= 0:
        return []
    out = []
    for _ in range(n * 3):
        a, b = rng.sample(pool, 2)
        edits = [list(e) for e in a] + [list(e) for e in b]
        name = "macro_" + ST.shash({"e": edits})[:8]
        if all(m["name"] != name for m in out):
            out.append({"name": name, "edits": edits, "uses": 0, "gain": 0.0})
        if len(out) == n:
            break
    return out


_old_apply_meta_edit = apply_meta_edit
_old_random_meta_edit = random_meta_edit


def apply_meta_edit(M: dict, e: tuple) -> dict | None:   # noqa: F811
    if e[0] in ("set_macro_rate", "set_invent_ops"):
        m = copy.deepcopy(M); m[e[0][4:]] = e[1]
        return None if mhash(m) == mhash(M) else m
    return _old_apply_meta_edit(M, e)


def random_meta_edit(rng: random.Random) -> tuple:     # noqa: F811
    t = rng.choice(META_EDIT_TYPES)
    if t == "set_macro_rate":
        return ("set_macro_rate", rng.choice((0.0, 0.25, 0.5)))
    if t == "set_invent_ops":
        return ("set_invent_ops", rng.choice((0, 1, 2)))
    return _old_random_meta_edit(rng, t)


_old_propose = propose


def propose(S: dict, M: dict, hist: dict, rng: random.Random):   # noqa: F811
    if M.get("macros") and rng.random() < M.get("macro_rate", 0.0):
        mac = rng.choice(M["macros"])
        c = apply_macro(S, mac)
        if c is not None:
            mac["uses"] += 1
            return c, [("macro", mac["name"])]
    return _old_propose(S, M, hist, rng)

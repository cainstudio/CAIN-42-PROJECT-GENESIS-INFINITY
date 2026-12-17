"""GENESIS-INF-1 held-out functions. Written 17 Dec 2026 before any inventor ran on them.
None is the same function as any SO-2 development or discovery task.
near = shares a building block with a development task (window span / hysteresis); far = does not."""
from cain.ksr81r import domains as D

def _wins(seq, k):
    w = max(1, min(abs(k), len(seq))); return [seq[i:i + w] for i in range(len(seq) - w + 1)]
def h01(inp): s = [sum(w) for w in _wins(*inp)]; return max(s) - min(s)
def h02(inp): q = inp[0]; return max((abs(q[i] - q[i-1]) for i in range(1, len(q))), default=0)
def h03(inp):
    q = inp[0]; m = q[0]; c = 0
    for x in q[1:]:
        if x > m: m = x; c += 1
    return c
def h04(inp):
    best = cur = 0
    for x in inp[0]:
        cur = cur + 1 if x > 0 else 0; best = max(best, cur)
    return best
def h05(inp): w = _wins(*inp); return max(w[-1]) - max(w[0])
def h06(inp): return sum(max(w) - min(w) for w in _wins(*inp))
def h07(inp): return sum(1 for w in _wins(*inp) if sum(w) > 0)
def h08(inp):
    q = inp[0]; lo = q[0]; best = 0
    for x in q:
        lo = min(lo, x); best = max(best, x - lo)
    return best
def h09(inp):
    q = inp[0]; d = [q[i] - q[i-1] for i in range(1, len(q))]; d = [x for x in d if x != 0]
    return sum(1 for i in range(1, len(d)) if (d[i] > 0) != (d[i-1] > 0))
def _latch(stream, p):
    s = 0; h = []
    for x in stream:
        if x >= p: s = 1
        elif x <= -p: s = 0
        h.append(s)
    return h
def h10(inp):
    q, p = inp; return sum(1 for i in range(1, len(q)) if q[i-1] < p <= q[i])
def h11(inp): return sum(_latch(*inp))
def h12(inp):
    best = cur = 0
    for s in _latch(*inp):
        cur = cur + 1 if s else 0; best = max(best, cur)
    return best

SPECS = [
    {"id": "inf_h01_winsum_range", "family": "window", "transfer": "far", "domain": "sequential", "fn": h01},
    {"id": "inf_h02_max_abs_step", "family": "order", "transfer": "far", "domain": "sequential", "fn": h02},
    {"id": "inf_h03_new_highs", "family": "order", "transfer": "far", "domain": "sequential", "fn": h03},
    {"id": "inf_h04_longest_pos_run", "family": "order", "transfer": "far", "domain": "sequential", "fn": h04},
    {"id": "inf_h05_lastmax_minus_firstmax", "family": "window", "transfer": "far", "domain": "sequential", "fn": h05},
    {"id": "inf_h06_sum_window_spans", "family": "window", "transfer": "near", "domain": "sequential", "fn": h06},
    {"id": "inf_h07_pos_windows", "family": "window", "transfer": "far", "domain": "sequential", "fn": h07},
    {"id": "inf_h08_max_rise", "family": "order", "transfer": "far", "domain": "sequential", "fn": h08},
    {"id": "inf_h09_turning_points", "family": "order", "transfer": "far", "domain": "sequential", "fn": h09},
    {"id": "inf_h10_cross_up_p", "family": "latch", "transfer": "far", "domain": "dynamic", "fn": h10},
    {"id": "inf_h11_latch_time", "family": "latch", "transfer": "near", "domain": "dynamic", "fn": h11},
    {"id": "inf_h12_latch_longest", "family": "latch", "transfer": "near", "domain": "dynamic", "fn": h12},
]
for s in SPECS:
    s.update(tier=4, out_type="int")
    D.TASKS_BY_ID[s["id"]] = s
IDS = [s["id"] for s in SPECS]

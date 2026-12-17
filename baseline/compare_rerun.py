"""Compare re-executed RSI-SO-2 rows with the original, per (arm, seed)."""
import json, sys
orig = json.load(open(sys.argv[1])); new = json.load(open(sys.argv[2]))
key = lambda r: (r['arm'], r['seed'])
O = {key(r): r for r in orig['rows']}; N = {key(r): r for r in new['rows']}
fields = ['final_process_solve', 'final_process_ops', 'final_process_fp', 'trajectory', 'library_size', 'v5_unlocked', 'v6_unlocked', 'final_per_task']
exact = 0; diffs = []
for k in O:
    if k not in N: diffs.append((k, 'missing')); continue
    bad = [f for f in fields if O[k].get(f) != N[k].get(f)]
    if bad: diffs.append((k, bad))
    else: exact += 1
print(f"pairs {len(O)}; identical on all compared fields {exact}; differing {len(diffs)}")
for d in diffs[:20]: print(' ', d)
errs = [k for k, r in N.items() if 'error' in r]; print('errors in re-run:', len(errs))

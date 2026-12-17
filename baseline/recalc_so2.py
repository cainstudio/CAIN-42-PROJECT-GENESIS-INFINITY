"""Independent recalculation of RSI-SO-2 from raw CONFIRM rows.
Written without reading the original verifiers. Stdlib only."""
import json, sys, math, statistics as st, hashlib, os
D = sys.argv[1]
T975 = {19: 2.093024}  # two-sided 95% t, df=19
def ci(x):
    m = st.mean(x); s = st.stdev(x); h = T975[len(x)-1]*s/math.sqrt(len(x)); return m, s, m-h, m+h
def tp(x):  # two-sided p for paired t via regularized incomplete beta (numeric)
    m=st.mean(x); s=st.stdev(x); n=len(x)
    if s==0: return 0.0
    t=abs(m/(s/math.sqrt(n))); df=n-1
    # integrate student t density numerically
    f=lambda u: (1+u*u/df)**(-(df+1)/2)
    c=math.gamma((df+1)/2)/(math.sqrt(df*math.pi)*math.gamma(df/2))
    N=20000; hi=t+60; h=(hi-t)/N
    area=sum(f(t+(i+.5)*h) for i in range(N))*h*c
    return 2*area
prereg = json.load(open(os.path.join(D,'RSI_SO2_PREREGISTRATION.json')))
pub = json.load(open(os.path.join(D,'RSI_SO2_RESULTS.json')))
out = {}
for salt in 'AB':
    raw = json.load(open(os.path.join(D,f'RSI_SO2_CONFIRM_{salt}.json')))
    assert raw['seeds'] == prereg['salts'][salt]['seeds'], 'seed mismatch'
    by = {}
    for r in raw['rows']: by.setdefault(r['arm'],{})[r['seed']] = r
    seeds = raw['seeds']
    summ = {}
    for arm, rs in by.items():
        assert sorted(rs) == sorted(seeds), (arm, 'missing seeds')
        tot = [sum(g['disc_ops']+g['process_ops'] for g in rs[s]['rows']) for s in seeds]
        summ[arm] = dict(final=st.mean(rs[s]['final_process_solve'] for s in seeds),
                         gen1=st.mean(rs[s]['trajectory'][0] for s in seeds),
                         genlast=st.mean(rs[s]['trajectory'][-1] for s in seeds),
                         fp=sum(rs[s]['final_process_fp'] for s in seeds),
                         total_ops=st.mean(tot), gens=len(rs[seeds[0]]['trajectory']))
    contr = {}
    fams = [(p['id'], p['control'], p.get('sesoi')) for p in prereg['primary'] if p['control']!='SELF_GEN1'] + \
           [(p['id'], p['control'], None) for p in prereg['secondary']]
    for pid, ctl, ses in fams:
        d = [by['FULL_RECURSIVE_META_V3'][s]['final_process_solve'] - by[ctl][s]['final_process_solve'] for s in seeds]
        m, sd, lo, hi = ci(d)
        contr[pid] = dict(control=ctl, mean=round(m,4), sd=round(sd,4), ci95=[round(lo,4),round(hi,4)], p=tp(d),
                          wins=sum(x>0 for x in d), losses=sum(x<0 for x in d), sesoi=ses,
                          ops_ratio=round(summ['FULL_RECURSIVE_META_V3']['total_ops']/summ[ctl]['total_ops'],4))
    g = [by['FULL_RECURSIVE_META_V3'][s]['trajectory'][-1]-by['FULL_RECURSIVE_META_V3'][s]['trajectory'][0] for s in seeds]
    m, sd, lo, hi = ci(g); contr['P5'] = dict(mean=round(m,4), ci95=[round(lo,4),round(hi,4)], p=tp(g), note=f"gen{summ['FULL_RECURSIVE_META_V3']['gens']}-gen1 (prereg said gen6)")
    # Holm over P1-P5
    ps = sorted([(contr[k]['p'],k) for k in ['P1','P2','P3','P4','P5']])
    for i,(p,k) in enumerate(ps): contr[k]['holm_ok'] = p <= 0.05/(5-i) and all(pp<=0.05/(5-j) for j,(pp,_) in enumerate(ps[:i]))
    # compare with published
    pubp = pub['salts'][salt]['paired']; diffs=[]
    for k,v in pubp.items():
        mine = contr[k.split('_')[0]]
        if abs(mine['mean']-v['mean'])>1e-4 or any(abs(a-b)>1e-4 for a,b in zip(mine['ci95'],v['ci95'])): diffs.append((k,v,mine))
    out[salt] = dict(summary={k:{kk:round(vv,4) if isinstance(vv,float) else vv for kk,vv in v.items()} for k,v in summ.items()}, contrasts=contr, mismatches_vs_published=diffs)
json.dump(out, sys.stdout, indent=1, default=str)

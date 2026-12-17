"""Independent recalculation of a CAIN meta-evolution study from raw CONFIRM rows (stdlib only).
usage: recalc_generic.py DIR PREREG CONFIRM_A CONFIRM_B"""
import json, sys, math, statistics as st, os
D, PRE, CA, CB = sys.argv[1:5]
T = {11: 2.200985, 19: 2.093024}
def p2(d):
    m=st.mean(d); s=st.stdev(d); n=len(d)
    if s==0: return 0.0 if m!=0 else 1.0
    t=abs(m/(s/math.sqrt(n))); df=n-1; c=math.gamma((df+1)/2)/(math.sqrt(df*math.pi)*math.gamma(df/2))
    N=20000; h=60/N; return 2*c*h*sum((1+(t+(i+.5)*h)**2/df)**(-(df+1)/2) for i in range(N))
pre=json.load(open(os.path.join(D,PRE))); res={}
for salt,f in (('A',CA),('B',CB)):
    raw=json.load(open(os.path.join(D,f))); by={}
    for r in raw['rows']: by.setdefault(r.get('so3_arm') or r['arm'],{})[r['seed']]=r
    seeds=raw['seeds']; out={}
    def tops(arm): return st.mean(by[arm][s].get('total_ops') or sum(g.get('disc_ops',0)+g.get('process_ops',0) for g in by[arm][s]['rows']) for s in seeds)
    for p in pre['primary']:
        t,c=p['treatment'],p['control']
        d=[by[t][s][p['metric']]-by[c][s][p['metric']] for s in seeds]; m=st.mean(d); h=T[len(d)-1]*st.stdev(d)/math.sqrt(len(d))
        out[p['id']]=dict(t=t,c=c,mean=round(m,4),ci=[round(m-h,4),round(m+h,4)],p=p2(d),sesoi=p['sesoi'],
            ops_ratio=round(tops(t)/tops(c),3),fp=sum(by[t][s]['final_process_fp'] for s in seeds),W=sum(x>0 for x in d),L=sum(x<0 for x in d))
    ps=sorted((v['p'],k) for k,v in out.items()); ok=True
    for i,(pp,k) in enumerate(ps): ok = ok and pp<=0.05/(len(ps)-i); out[k]['holm']=ok
    res[salt]=dict(n=len(seeds),arms={a:dict(final=round(st.mean(by[a][s]['final_process_solve'] for s in seeds),4),
                 gain=round(st.mean(by[a][s]['trajectory'][-1]-by[a][s]['trajectory'][0] for s in seeds),4),
                 total_ops=round(tops(a),1)) for a in by},contrasts=out)
json.dump(res,sys.stdout,indent=1)

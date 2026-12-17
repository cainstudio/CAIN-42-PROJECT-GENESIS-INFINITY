// GENESIS INFINITY — decisive meta-improvement test (fixed seed confound).
// Question: does a variance-reduced meta-improver produce a successor that beats its frozen
//           parent (I0) on PROTECTED tasks, matched and paired via common random numbers?
#include "meta.h"
#include <cstdio>
#include <vector>
#include <algorithm>
#include <chrono>
using namespace std;
static double now_s(){static auto t0=chrono::high_resolution_clock::now();return chrono::duration<double>(chrono::high_resolution_clock::now()-t0).count();}
static double meanv(const vector<double>&v){double s=0;for(double x:v)s+=x;return v.empty()?0:s/v.size();}
static double metaScore(const G&g,int K,u64 base,int B){double s=0;for(int w=0;w<K;w++)s+=episode(g, w&1, mix(base,w), B, 2);return 100.0*s/K;}
static double protScore(const G&g,const vector<u64>&worlds,int B){double s=0;for(u64 ws:worlds)s+=episode(g,3+(ws&1),ws,B,2);return 100.0*s/worlds.size();}
static G mutate(const G&p,u64 seed){Rng r(seed);G g=p;for(int i=0;i<1+r.n(3);i++){int j=r.n((int)g.size());g[j]=min(1.0f,max(0.0f,(float)(g[j]+r.g()*0.2)));}return g;}
struct Stat{double m,lo,hi;int n;};
static Stat boot(const vector<double>&v){Stat s;s.n=v.size();s.m=meanv(v);Rng r(1);vector<double>b;for(int k=0;k<4000;k++){double t=0;for(size_t i=0;i<v.size();i++)t+=v[r.n(v.size())];b.push_back(t/v.size());}sort(b.begin(),b.end());s.lo=b[100];s.hi=b[3899];return s;}
static double signp(const vector<double>&v){int n=v.size();double o=0;for(double x:v)o+=x;o=fabs(o);if(n<=16){int c=0,t=1<<n;for(int m=0;m<t;m++){double s=0;for(int i=0;i<n;i++)s+=(m&(1<<i))?v[i]:-v[i];if(fabs(s)+1e-9>=o)c++;}return (double)c/t;}Rng r(9);int ge=0;for(int k=0;k<20000;k++){double s=0;for(double x:v)s+=(r.u()<.5)?x:-x;if(fabs(s)+1e-9>=o)ge++;}return (ge+1.0)/20001.0;}
int main(int argc,char**argv){
  int N=argc>1?atoi(argv[1]):6, KD=argc>2?atoi(argv[2]):16, KE=argc>3?atoi(argv[3]):48, B=argc>4?atoi(argv[4]):1200, STEPS=argc>5?atoi(argv[5]):40;
  G parent=I0();
  printf("META-CLIMB  N=%d KD=%d KE=%d B=%d STEPS=%d\n",N,KD,KE,B,STEPS);
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  printf("parent (I0) = %s\n", show(parent).c_str());
  vector<double> dMeta,dRand,dLongB; vector<int> regMeta,regRand;
  for(int s=0;s<N;s++){
    u64 mseed = mix(31337,(u64)s);
    // protected eval worlds: same for all arms in this seed (common random numbers)
    vector<u64> pworlds; for(int w=0;w<KE;w++) pworlds.push_back(mix(20261217+s*7,w)|1ull<<62);
    // meta-improver: hill-climb, select on dev (KD worlds), common stream
    Rng hr(mseed); G cur=parent; double curS=metaScore(cur,KD,mseed,B);
    G best=cur; double bestS=curS;
    for(int st=0;st<STEPS;st++){G c=mutate(cur,hr.next());double cs=metaScore(c,KD,mseed^st,B);if(cs>curS){cur=c;curS=cs;}if(cs>bestS){best=c;bestS=cs;}}
    // random-search control: same # evals, random restart, keeps best
    Rng rr(mseed^1); G rbest=parent; double rbestS=metaScore(parent,KD,mseed^999,B);
    for(int st=0;st<STEPS;st++){G c=mutate(parent,rr.next());double cs=metaScore(c,KD,mseed^(st+5000),B);if(cs>rbestS){rbest=c;rbestS=cs;}}
    double pP=protScore(parent,pworlds,B), pM=protScore(best,pworlds,B), pR=protScore(rbest,pworlds,B), pL=protScore(parent,pworlds,B*2);
    dMeta.push_back(pM-pP); dRand.push_back(pR-pP); dLongB.push_back(pL-pP);
    regMeta.push_back(pM<pP?1:0); regRand.push_back(pR<pP?1:0);
    printf("seed %d: parent=%.2f meta=%.2f rand=%.2f parent2xbudget=%.2f  (meta-parent=%.2f)\n",s,pP,pM,pR,pL,pM-pP);
    fflush(stdout);
  }
  auto P=[&](const char*n,const vector<double>&v){Stat t=boot(v);printf("%-28s n=%d mean=%+.3f ci=[%+.3f,%+.3f] p_sign=%.3f\n",n,t.n,t.m,t.lo,t.hi,signp(v));};
  printf("\n=== PAIRED DELTAS on PROTECTED domains (common random numbers) ===\n");
  P("meta-successor - parent", dMeta);
  P("random-successor - parent", dRand);
  P("parent(2x budget) - parent", dLongB);
  int rm=0,rr=0; for(int x:regMeta)rm+=x; for(int x:regRand)rr+=x;
  printf("\nprotected-regression share: meta=%d/%d random=%d/%d\n",rm,N,rr,N);
  printf("\nMETA COST: %d steps x %d dev-worlds x %d trials = %d practice trials per successor (vs parent 0).\n",STEPS,KD,B,STEPS*KD*B);
  printf("elapsed_s=%.1f\n",now_s());
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  return 0;
}

// GENESIS REACHABILITY — coordinated (evolutionary) meta-improver vs local hill-climb.
// Question: can population search with crossover + multi-slot mutation autonomously reach a
//           better improver from parent I0, where local single-point mutation could not?
#include "meta.h"
#include <cstdio>
#include <vector>
#include <algorithm>
#include <chrono>
using namespace std;
static double now_s(){static auto t0=chrono::high_resolution_clock::now();return chrono::duration<double>(chrono::high_resolution_clock::now()-t0).count();}
static double meanv(const vector<double>&v){double s=0;for(double x:v)s+=x;return v.empty()?0:s/v.size();}
static double metaScore(const G&g,int K,u64 base,int B){double s=0;for(int w=0;w<K;w++)s+=episode(g, w&1, mix(base,w), B, 2);return 100.0*s/K;}
static double protScore(const G&g,const vector<u64>&w,int B){double s=0;for(u64 x:w)s+=episode(g,3+(x&1),x,B,2);return 100.0*s/w.size();}
static G multi_mutate(const G&p,u64 seed,int k){Rng r(seed);G g=p;for(int i=0;i<k;i++){int j=r.n((int)g.size());g[j]=min(1.0f,max(0.0f,(float)r.u()));}return g;}
static G crossover(const G&a,const G&b,u64 seed){Rng r(seed);G c=a;for(int i=0;i<(int)c.size();i++)if(r.u()<0.5)c[i]=b[i];return c;}
struct Stat{double m,lo,hi;int n;};
static Stat boot(const vector<double>&v){Stat s;s.n=v.size();s.m=meanv(v);Rng r(1);vector<double>b;for(int k=0;k<4000;k++){double t=0;for(size_t i=0;i<v.size();i++)t+=v[r.n(v.size())];b.push_back(t/v.size());}sort(b.begin(),b.end());s.lo=b[100];s.hi=b[3899];return s;}
static double signp(const vector<double>&v){int n=v.size();double o=0;for(double x:v)o+=x;o=fabs(o);if(n<=12){int c=0,t=1<<n;for(int m=0;m<t;m++){double s=0;for(int i=0;i<n;i++)s+=(m&(1<<i))?v[i]:-v[i];if(fabs(s)+1e-9>=o)c++;}return (double)c/t;}Rng r(9);int ge=0;for(int k=0;k<20000;k++){double s=0;for(double x:v)s+=(r.u()<.5)?x:-x;if(fabs(s)+1e-9>=o)ge++;}return (ge+1.0)/20001.0;}
int main(int argc,char**argv){
  int N=argc>1?atoi(argv[1]):5, K=argc>2?atoi(argv[2]):16, KE=argc>3?atoi(argv[3]):40, B=argc>4?atoi(argv[4]):1000;
  int POP=argc>5?atoi(argv[5]):12, GEN=argc>6?atoi(argv[6]):8;
  G parent=I0(), hand=HAND();
  printf("COORDINATED META-IMPROVER  N=%d K=%d KE=%d B=%d POP=%d GEN=%d\n",N,K,KE,B,POP,GEN);
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  printf("parent (I0) = %s\nHAND (pos ctrl) = %s\n", show(parent).c_str(), show(hand).c_str());
  vector<double> dCoord,dRand,dHand;
  for(int s=0;s<N;s++){
    u64 base=mix(515151,(u64)s);
    vector<u64> pw; for(int w=0;w<KE;w++) pw.push_back(mix(20261217+s*7,w)|1ull<<62);
    // coordinated evolutionary search (autonomous; HAND never given as input)
    Rng er(mix(base,7));
    vector<G> pop; for(int i=0;i<POP;i++) pop.push_back(multi_mutate(parent,er.next(),3));
    vector<double> sc(POP);
    for(int g=0;g<GEN;g++){
      for(int i=0;i<POP;i++) sc[i]=metaScore(pop[i],K,base^(g*1000+i),B);
      vector<int> ix(POP); for(int i=0;i<POP;i++)ix[i]=i;
      sort(ix.begin(),ix.end(),[&](int a,int b){return sc[a]>sc[b];});
      vector<G> np; for(int i=0;i<POP/2;i++) np.push_back(pop[ix[i]]);
      while((int)np.size()<POP){ int a=ix[er.n(POP/2)], b=ix[er.n(POP/2)]; G c=crossover(pop[a],pop[b],er.next()); c=multi_mutate(c,er.next(),2+er.n(3)); np.push_back(c); }
      pop=np;
    }
    G best=pop[0]; double bs=metaScore(pop[0],K,base^999999,B);
    for(int i=1;i<POP;i++){double x=metaScore(pop[i],K,base^(999999+i),B); if(x>bs){bs=x;best=pop[i];}}
    // random coordinated control: same # evals, random policies
    Rng rr(mix(base,13)); G rbest=parent; double rbs=metaScore(parent,K,base^777,B);
    int evals=POP*GEN;
    for(int e=0;e<evals;e++){G c=multi_mutate(parent,rr.next(),2+rr.n(3));double x=metaScore(c,K,base^(e+1),B);if(x>rbs){rbs=x;rbest=c;}}
    double pP=protScore(parent,pw,B), pC=protScore(best,pw,B), pR=protScore(rbest,pw,B), pH=protScore(hand,pw,B);
    dCoord.push_back(pC-pP); dRand.push_back(pR-pP); dHand.push_back(pH-pP);
    printf("seed %d: parent=%.2f coord=%.2f randcoord=%.2f HAND=%.2f  (coord-parent=%.2f, HAND-parent=%.2f)\n",s,pP,pC,pR,pH,pC-pP,pH-pP);
    fflush(stdout);
  }
  auto P=[&](const char*n,const vector<double>&v){Stat t=boot(v);printf("%-30s n=%d mean=%+.3f ci=[%+.3f,%+.3f] p_sign=%.3f\n",n,t.n,t.m,t.lo,t.hi,signp(v));};
  printf("\n=== PAIRED DELTAS on PROTECTED (common random numbers) ===\n");
  P("coordinated - parent", dCoord);
  P("random-coordinated - parent", dRand);
  P("HAND(positive ctrl) - parent", dHand);
  printf("\nMETA COST: POP=%d x GEN=%d x K=%d x B=%d = %d practice trials per successor.\n",POP,GEN,K,B,POP*GEN*K*B);
  printf("elapsed_s=%.1f\n",now_s());
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  return 0;
}

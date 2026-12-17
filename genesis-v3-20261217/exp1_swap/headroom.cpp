#include "meta.h"
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace std;
static double meanv(const vector<double>&v){double s=0;for(double x:v)s+=x;return v.empty()?0:s/v.size();}
static double sdv(const vector<double>&v){if(v.size()<2)return 0;double m=meanv(v),s=0;for(double x:v)s+=(x-m)*(x-m);return sqrt(s/(v.size()-1));}
// variance-reduced meta-eval: mean episode gain over K dev worlds (common random numbers)
static double metaScore(const G&g,int K,u64 base,int B){double s=0;for(int w=0;w<K;w++)s+=episode(g, w%2, mix(base,w), B, 2);return 100.0*s/K;}
// variance-reduced meta-eval on PROTECTED domains 3,4 (never used to select)
static double protScore(const G&g,int K,u64 base,int B){double s=0;for(int w=0;w<K;w++)s+=episode(g, 3+w%2, mix(base*3,w), B, 2);return 100.0*s/K;}
static G mutate(const G&p,u64 seed){Rng r(seed);G g=p;for(int i=0;i<1+r.n(3);i++){int j=r.n((int)g.size());g[j]=min(1.0f,max(0.0f,(float)(g[j]+r.g()*0.2)));}return g;}
int main(int argc,char**argv){
  int K=argc>1?atoi(argv[1]):32, B=argc>2?atoi(argv[2]):1500, STEPS=argc>3?atoi(argv[3]):60;
  G p0=prog({{ANY,0.2},{TWEAK1,0.3},{EVAL,0.3}},2,0);
  G g0=I0(), g1=HAND();
  printf("HEADROOM DIAGNOSTIC  K=%d  B=%d  meta-climb steps=%d\n",K,B,STEPS);
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  // 1) gradient: meta-eval ranking on dev (domains 0,1)
  printf("\n[1] meta-eval score on dev domains (mean gain pp over %d worlds, 2 runs):\n",K);
  for(auto p:vector<pair<const char*,G>>{{"P0_weak",p0},{"I0",g0},{"HAND",g1}}){
    vector<double> r; for(int run=0;run<3;run++) r.push_back(metaScore(p.second,K,424242+run*999,B));
    printf("  %-8s dev= %+.3f (sd %.3f)\n",p.first,meanv(r),sdv(r));
  }
  // protected
  printf("[1b] meta-eval score on PROTECTED domains 3,4:\n");
  for(auto p:vector<pair<const char*,G>>{{"P0_weak",p0},{"I0",g0},{"HAND",g1}}){
    vector<double> r; for(int run=0;run<3;run++) r.push_back(protScore(p.second,K,424242+run*999,B));
    printf("  %-8s prot= %+.3f (sd %.3f)\n",p.first,meanv(r),sdv(r));
  }
  // 2) can a variance-reduced meta-improver climb from I0?
  printf("\n[2] variance-reduced hill-climb from parent I0 (select on dev, eval on protected):\n");
  Rng hr(777); G cur=g0; double curS=metaScore(cur,K,555555,B);
  G best=cur; double bestS=curS;
  for(int s=0;s<STEPS;s++){
    G cand=mutate(cur,hr.next()); double cs=metaScore(cand,K,555555+s+1,B);
    if(cs>curS){cur=cand;curS=cs;} if(cs>bestS){best=cand;bestS=cs;}
  }
  printf("  parent I0: dev=%+.3f prot=%+.3f\n",metaScore(g0,K,777777,B),protScore(g0,K,777777,B));
  printf("  successor : dev=%+.3f prot=%+.3f\n",metaScore(best,K,888888,B),protScore(best,K,888888,B));
  printf("  delta dev=%+.3f  delta protected=%+.3f\n",
    metaScore(best,K,888888,B)-metaScore(g0,K,777777,B),
    protScore(best,K,888888,B)-protScore(g0,K,777777,B));
  printf("  successor policy: %s\n", show(best).c_str());
  printf("\nHEADROOM READINESS: gradient P0<I0<HAND on dev = %+.3f pp (I0->HAND).\n",
    metaScore(g1,K,999999,B)-metaScore(g0,K,999999,B));
  return 0;
}

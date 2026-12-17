// GENESIS V4 Mission 3 (prep) — toy improver swap test, REPAIRED substrate.
// Same methodology as genesis-v3-20261217/exp1_swap/swap_test.cpp, with two fixes:
//   1. frozen parent re-parented onto P_rank (non-degenerate: episode has non-zero mean+spread);
//   2. variance-reduced meta-eval: each practice trial averages K episodes under common random numbers.
// Headers reused unchanged from the frozen toy. This is a synthetic methodology check, not CAIN capability.
#include "meta.h"
#include <chrono>
#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;
using clk=chrono::high_resolution_clock;
static double now_s(){static auto t0=clk::now();return chrono::duration<double>(clk::now()-t0).count();}
static double meanv(const vector<double>&v){double s=0;for(double x:v)s+=x;return v.empty()?0:s/v.size();}
struct Stat{double m=0,lo=0,hi=0,sd=0;int n=0;};
static Stat boot95(const vector<double>&v){Stat s;s.n=(int)v.size();if(v.empty())return s;double sum=0;for(double x:v)sum+=x;s.m=sum/v.size();double ss=0;for(double x:v)ss+=(x-s.m)*(x-s.m);s.sd=v.size()>1?sqrt(ss/(v.size()-1)):0;Rng r(12345);vector<double>bs;bs.reserve(4000);for(int b=0;b<4000;b++){double t=0;for(size_t i=0;i<v.size();i++)t+=v[r.n((int)v.size())];bs.push_back(t/v.size());}sort(bs.begin(),bs.end());s.lo=bs[(int)(0.025*bs.size())];s.hi=bs[min((int)bs.size()-1,(int)(0.975*bs.size()))];return s;}
static double sign_p_two(const vector<double>&v){int n=(int)v.size();if(!n)return 1.0;double obs=0;for(double x:v)obs+=x;obs=fabs(obs);if(n<=20){int cnt=0,total=1<<n;for(int msk=0;msk<total;msk++){double s=0;for(int i=0;i<n;i++)s+=(msk&(1<<i))?v[i]:-v[i];if(fabs(s)+1e-12>=obs)cnt++;}return (double)cnt/total;}Rng r(99);int ge=0,N=20000;for(int k=0;k<N;k++){double s=0;for(double x:v)s+=(r.u()<0.5)?x:-x;if(fabs(s)+1e-12>=obs)ge++;}return (double)(ge+1)/(N+1);}
static void Pstat(const char*name,const vector<double>&v){Stat s=boot95(v);printf("%-30s n=%d mean=%+.4f sd=%.4f ci95=[%+.4f,%+.4f] p_sign=%.4f\n",name,s.n,s.m,s.sd,s.lo,s.hi,sign_p_two(v));fflush(stdout);}

// Repaired frozen parent (non-degenerate): BEST/RANK/TWEAKK/EVAL/KEEP, keep 4, caution .3.
static G P0(){ return prog({{BEST,0},{RANK,.5},{TWEAKK,.3},{EVAL,.4},{KEEP,.5}}, 4, .3); }

// Variance-reduced meta problem: each practice trial = mean of K episodes (fresh practice worlds, domains 0/1).
struct Meta2:Problem{G x;int B,K;Meta2(G s,int b,int k):x(s),B(b),K(k){}int dim()override{return IDIM;}G start()override{return x;}
  void trials(const G&g,Rng&r,int n,vector<double>&o)override{o.clear();for(int i=0;i<n;i++){double acc=0;for(int j=0;j<K;j++){u64 s=r.next()|1ull<<63;acc+=episode(g,r.n(2),s,B,1);}o.push_back(acc/K);}}
  double heldout(const G&)override{return 0;}};

static double succGain(const G&succ,int d,u64 ws,int B,int run){return 100.0*episode(succ,d,ws,B,run);}
static vector<double> evalSuccessor(const G&succ,int d,const vector<u64>&worlds,int B,int run){vector<double>v;for(u64 ws:worlds)v.push_back(succGain(succ,d,ws,B,run));return v;}

int main(int argc,char**argv){
  int W=argc>1?atoi(argv[1]):12, M=argc>2?atoi(argv[2]):60, BI=argc>3?atoi(argv[3]):600;
  int BE=argc>4?atoi(argv[4]):800, K=argc>5?atoi(argv[5]):4;
  u64 base=argc>6?strtoull(argv[6],0,10):424242;
  G parent=P0(); G g0=I0(); G g1=HAND();
  printf("{\"study\":\"GENESIS-V4-SWAP-REPAIRED\",\"W\":%d,\"M\":%d,\"B_inner\":%d,\"B_eval\":%d,\"K\":%d,\"base\":%llu}\n",W,M,BI,BE,K,(unsigned long long)base);
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
  printf("P0 (repaired parent) = %s\n", show(parent).c_str());
  printf("I0 (orig algorithm)  = %s\n", show(g0).c_str());
  printf("I1 (imprv algorithm) = %s\n", show(g1).c_str());
  fflush(stdout);
  struct Rec{int arm;double gA[5],gB[5],gC[5],gR[5];};
  vector<Rec> rec(W);
  vector<u64> evalWorlds[5];
  for(int d=0;d<5;d++)for(int w=0;w<W;w++)evalWorlds[d].push_back(mix(base*5000+(u64)d*1000+w,909));
  for(int w=0;w<W;w++){
    u64 metaSeed=mix(base,(u64)w);
    G SA,SB,SC;
    {Meta2 m(parent,BI,K);Rng r(metaSeed);SA=improve(g0,m,M,r);}
    {Meta2 m(parent,BI,K);Rng r(metaSeed);SB=improve(g1,m,M,r);}
    {Meta2 m(parent,BI,K);Rng r(metaSeed);SC=improve(g0,m,2*M,r);}
    G SR=parent;
    for(int d=0;d<5;d++){
      rec[w].gA[d]=meanv(evalSuccessor(SA,d,evalWorlds[d],BE,7));
      rec[w].gB[d]=meanv(evalSuccessor(SB,d,evalWorlds[d],BE,7));
      rec[w].gC[d]=meanv(evalSuccessor(SC,d,evalWorlds[d],BE,7));
      rec[w].gR[d]=meanv(evalSuccessor(SR,d,evalWorlds[d],BE,7));
    }
    printf("{\"seed\":%d,\"SA\":[%.4f,%.4f,%.4f,%.4f,%.4f],\"SB\":[%.4f,%.4f,%.4f,%.4f,%.4f],\"SC\":[%.4f,%.4f,%.4f,%.4f,%.4f],\"SR\":[%.4f,%.4f,%.4f,%.4f,%.4f]}\n",
      w,rec[w].gA[0],rec[w].gA[1],rec[w].gA[2],rec[w].gA[3],rec[w].gA[4],
      rec[w].gB[0],rec[w].gB[1],rec[w].gB[2],rec[w].gB[3],rec[w].gB[4],
      rec[w].gC[0],rec[w].gC[1],rec[w].gC[2],rec[w].gC[3],rec[w].gC[4],
      rec[w].gR[0],rec[w].gR[1],rec[w].gR[2],rec[w].gR[3],rec[w].gR[4]);
    fflush(stdout);
  }
  auto col=[&](int arm,int d){vector<double>v;for(int w=0;w<W;w++)v.push_back(arm==0?rec[w].gA[d]:arm==1?rec[w].gB[d]:arm==2?rec[w].gC[d]:rec[w].gR[d]);return v;};
  auto delta=[&](int a,int b,int d){vector<double>v;for(int w=0;w<W;w++)v.push_back((a==0?rec[w].gA[d]:a==1?rec[w].gB[d]:a==2?rec[w].gC[d]:rec[w].gR[d])-(b==0?rec[w].gA[d]:b==1?rec[w].gB[d]:b==2?rec[w].gC[d]:rec[w].gR[d]));return v;};
  vector<double> aggA,aggB,aggC,aggR;
  for(int w=0;w<W;w++){aggA.push_back((rec[w].gA[3]+rec[w].gA[4])/2);aggB.push_back((rec[w].gB[3]+rec[w].gB[4])/2);aggC.push_back((rec[w].gC[3]+rec[w].gC[4])/2);aggR.push_back((rec[w].gR[3]+rec[w].gR[4])/2);}
  printf("\n=== DECISIVE: protected-domain aggregate (domains 3+4) ===\n");
  Pstat("  A_I0(M) protected agg",aggA); Pstat("  B_HAND(M) protected agg",aggB); Pstat("  C_I0(2M) protected agg",aggC); Pstat("  R0 parent protected agg",aggR);
  vector<double> dBA,dCA,dAR,dBR,dBC;
  for(int w=0;w<W;w++){dBA.push_back(aggB[w]-aggA[w]);dCA.push_back(aggC[w]-aggA[w]);dAR.push_back(aggA[w]-aggR[w]);dBR.push_back(aggB[w]-aggR[w]);dBC.push_back(aggB[w]-aggC[w]);}
  Pstat("  B-A (improved - original)",dBA); Pstat("  C-A (more compute - original)",dCA); Pstat("  A-R0 (original - none)",dAR); Pstat("  B-R0 (improved - none)",dBR); Pstat("  B-C (improved - more compute)",dBC);
  int regA=0,regB=0,regC=0;
  for(int w=0;w<W;w++){double p=(rec[w].gR[3]+rec[w].gR[4])/2;if(aggA[w]<p)regA++;if(aggB[w]<p)regB++;if(aggC[w]<p)regC++;}
  printf("\n=== NO-REGRESSION (protected) ===\n  share of seeds with protected regression: A=%.3f B=%.3f C=%.3f (of %d)\n",(double)regA/W,(double)regB/W,(double)regC/W,W);
  printf("\n=== SUMMARY ===\n  B-A protected = %.4f [%.4f,%.4f] p=%.4f\n",boot95(dBA).m,boot95(dBA).lo,boot95(dBA).hi,sign_p_two(dBA));
  printf("  C-A protected = %.4f [%.4f,%.4f] p=%.4f\n",boot95(dCA).m,boot95(dCA).lo,boot95(dCA).hi,sign_p_two(dCA));
  printf("toy numeric-policy domain; single machine; no external replication; N=%d seeds\n",W);
  printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED  independent external replications: 0\n");
  printf("elapsed_s=%.2f\n",now_s());
  return 0;
}

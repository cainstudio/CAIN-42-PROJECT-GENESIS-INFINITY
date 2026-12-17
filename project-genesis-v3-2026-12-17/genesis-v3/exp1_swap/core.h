// An IMPROVER is a short program that improves any artifact it is given, using only noisy scores.
// Artifacts (a solver's search policy, or another improver) share one representation: numbers in [0,1].
// So an improver can be applied to itself. Nothing here knows which kind of artifact it is working on.
#pragma once
#include <vector>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <algorithm>
#include <functional>
using namespace std; typedef uint64_t u64; typedef vector<float> G;
struct Rng{u64 s;Rng(u64 a=1){s=a*0x9E3779B97F4A7C15ull+0x1234567;for(int i=0;i<4;i++)next();}
 u64 next(){u64 z=(s+=0x9E3779B97F4A7C15ull);z=(z^z>>30)*0xBF58476D1CE4E5B9ull;z=(z^z>>27)*0x94D049BB133111EBull;return z^z>>31;}
 double u(){return (next()>>11)*(1.0/9007199254740992.0);} int n(int k){return (int)(u()*k);}
 double g(){return sqrt(-2*log(1-u()))*cos(6.283185307179586*u());}};
static u64 mix(u64 a,u64 b){Rng r(a^(b*0xD6E8FEB86659FD93ull));return r.next();}
// A problem supplies: dimension, a starting artifact, score of one practice trial, and (evaluator only) a held-out score.
struct Problem{virtual ~Problem(){} virtual int dim()=0; virtual G start()=0; virtual void trials(const G&,Rng&,int n,vector<double>&out)=0; virtual double heldout(const G&)=0;};
enum{NOP,BEST,ANY,RANK,TWEAK1,TWEAKK,RESET,CROSS,MOVE,EVAL,DROP,KEEP,REPLACE,RECHECK,ADAPT,FLIP,MIX,SPREAD,NINS};
static const char*INS[]={"nop","best","any","rank","tweak1","tweakk","reset","cross","move","eval","drop","keep","replace","recheck","adapt","flip","mix","spread"};
const int SLOTS=10,IDIM=2*SLOTS+2;
struct Ent{G g;double s=0,q=0;int n=0;double m()const{return n?s/n:-1e9;}
 double se()const{if(n<2)return 0.5;double v=(q-s*s/n)/(n-1);return sqrt((v>0?v:0)/n+1.0/(4.0*n*n));}
 double low(double c)const{return n?m()-c*se():-1e9;}};
static float cl(double x){return x<0?0:x>1?1:(float)x;}
// Run improver program P on problem q, spending exactly `budget` practice trials. Returns the artifact it chooses.
static G improve(const G&P,Problem&q,int budget,Rng&r,vector<int>*use=0,int start=8){
 int D=q.dim(),cap=2+(int)(P[2*SLOTS]*P[2*SLOTS]*62.99),left=budget; double c=2*P[2*SLOTS+1],sc=0.3; vector<Ent>A(1); A[0].g=q.start();
 vector<double>ys;auto ev=[&](Ent&e,int k){k=min(k,left);if(k<=0)return;left-=k;q.trials(e.g,r,k,ys);for(double y:ys){e.s+=y;e.q+=y*y;e.n++;}};
 auto best=[&](){int b=0;for(int i=1;i<(int)A.size();i++)if(A[i].low(c)>A[b].low(c))b=i;return b;};
 ev(A[0],start); Ent cur=A[0];int par=0;bool kept=false;
 while(left>0){int before=left;
  for(int i=0;i<SLOTS&&left>0;i++){int o=min((int)(P[2*i]*NINS),NINS-1);double a=P[2*i+1];if(use)(*use)[o]++;
   auto take=[&](int j){par=j;cur=Ent();cur.g=A[j].g;};
   switch(o){
   case BEST:take(best());break;
   case ANY:take(r.n(A.size()));break;
   case RANK:{vector<int>ix(A.size());for(int j=0;j<(int)ix.size();j++)ix[j]=j;sort(ix.begin(),ix.end(),[&](int x,int y){return A[x].low(c)>A[y].low(c)||(A[x].low(c)==A[y].low(c)&&x<y);});take(ix[min((int)ix.size()-1,(int)(pow(r.u(),1+4*a)*ix.size()))]);break;}
   case TWEAK1:{int j=r.n(D);cur.g[j]=cl(cur.g[j]+r.g()*sc*2*a);cur.n=0;cur.s=cur.q=0;break;}
   case TWEAKK:{double p=(1+a*a*D)/D;for(int j=0;j<D;j++)if(r.u()<p)cur.g[j]=cl(cur.g[j]+r.g()*sc);cur.n=0;cur.s=cur.q=0;break;}
   case RESET:{int k=1+(int)(a*a*D/2);while(k--)cur.g[r.n(D)]=r.u();cur.n=0;cur.s=cur.q=0;break;}
   case CROSS:{const G&h=A[r.n(A.size())].g;for(int j=0;j<D;j++)if(r.u()<a)cur.g[j]=h[j];cur.n=0;cur.s=cur.q=0;break;}
   case MOVE:{const G&h=A[best()].g,&w=A[r.n(A.size())].g;for(int j=0;j<D;j++)cur.g[j]=cl(cur.g[j]+a*(h[j]-w[j]));cur.n=0;cur.s=cur.q=0;break;}
   case MIX:{vector<int>ix(A.size());for(int j=0;j<(int)ix.size();j++)ix[j]=j;int top=max(1,(int)ceil(a*ix.size()));partial_sort(ix.begin(),ix.begin()+top,ix.end(),[&](int x,int y){double u=A[x].low(c),v=A[y].low(c);return u>v||(u==v&&x<y);});for(int j=0;j<D;j++)cur.g[j]=A[ix[r.n(top)]].g[j];par=ix[0];cur.n=0;cur.s=cur.q=0;break;}
   case SPREAD:{for(int j=0;j<D;j++)if(r.u()<a)cur.g[j]=cl(cur.g[j]+(A[r.n(A.size())].g[j]-A[r.n(A.size())].g[j])*0.7+r.g()*0.02);cur.n=0;cur.s=cur.q=0;break;}
   case EVAL:ev(cur,1+(int)(a*a*64));break;
   case DROP:if(cur.n&&A[par].n&&cur.m()<A[par].m()-2*a*cur.se()){i=SLOTS;kept=false;}break;
   case KEEP:if(cur.n){kept=cur.m()>A[par].m();if((int)A.size()<cap)A.push_back(cur);else{int w=0;for(int j=1;j<(int)A.size();j++)if(A[j].low(c)<A[w].low(c))w=j;if(cur.low(c)>A[w].low(c)){A[w]=cur;}}}break;
   case REPLACE:if(cur.n){double z=sqrt(cur.se()*cur.se()+A[par].se()*A[par].se());kept=cur.m()>A[par].m()+2*a*z;if(kept)A[par]=cur;}break;
   case RECHECK:ev(A[best()],1+(int)(a*a*64));break;
   case ADAPT:sc=min(1.0,max(0.01,kept?sc*(1+a):sc/(1+a/4)));break;
   case FLIP:if(cur.n&&A[par].n&&cur.m()<A[par].m()){for(int j=0;j<D;j++)cur.g[j]=cl(2*A[par].g[j]-cur.g[j]);cur.n=0;cur.s=cur.q=0;}break;}}
  if(left==before)left--;} // a pass that learns nothing still costs one trial
 return A[best()].g;}
static G prog(vector<pair<int,double>>v,double cap,double c){G g(IDIM,0.f);for(int i=0;i<SLOTS;i++){int o=i<(int)v.size()?v[i].first:NOP;g[2*i]=(o+0.5)/NINS;g[2*i+1]=i<(int)v.size()?v[i].second:0;}g[2*SLOTS]=sqrt((cap-1.5)/62.99);g[2*SLOTS+1]=c/2;return g;}
static string show(const G&P){string s;char b[40];for(int i=0;i<SLOTS;i++){int o=min((int)(P[2*i]*NINS),NINS-1);if(o==NOP)continue;snprintf(b,40,"%s(%.2f) ",INS[o],P[2*i+1]);s+=b;}snprintf(b,40,"| keep %d, caution %.2f",2+(int)(P[2*SLOTS]*P[2*SLOTS]*62.99),2*P[2*SLOTS+1]);return s+b;}

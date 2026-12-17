// The upper level: the artifact being improved is itself an improver. One practice trial = one whole episode in a fresh practice world.
#pragma once
#include "sealed.h"
#include <array>
#include <memory>
const int NS=64;
static unique_ptr<Problem> mk(int d,u64 s){if(d==3)return unique_ptr<Problem>(new Sat(s));if(d==4)return unique_ptr<Problem>(new Sched(s));return unique_ptr<Problem>(new World(d,s,NS));}
// gain of improver g in one world: solved share on held-out tasks after its work, minus before
static double episode(const G&g,int d,u64 s,int B,u64 run){auto q=mk(d,s);Rng r(mix(s,run));G a=improve(g,*q,B,r);return q->heldout(a)-q->heldout(q->start());}
struct Meta:Problem{G x;int B;Meta(G s,int b):x(s),B(b){} int dim()override{return IDIM;} G start()override{return x;}
 void trials(const G&g,Rng&r,int n,vector<double>&o)override{o.clear();for(int i=0;i<n;i++){u64 s=r.next()|1ull<<63;o.push_back(episode(g,r.n(2),s,B,1));}} // practice worlds: seeds with the top bit set, domains 0 and 1 only
 double heldout(const G&)override{return 0;}};
static vector<double> quality(const G&g,int d,u64 base,int W,int B){vector<double>v;for(int w=0;w<W;w++)v.push_back(episode(g,d,base*1000+w,B,2));return v;}
static double avg(const vector<double>&v){double s=0;for(double x:v)s+=x;return s/v.size();}
static const G&I0(){static G g=prog({{BEST,0},{TWEAK1,.5},{EVAL,.5},{REPLACE,0}},2,0);return g;}
static const G&HAND(){static G g=prog({{RANK,.4},{CROSS,.4},{MOVE,.4},{TWEAKK,.4},{EVAL,.35},{DROP,.3},{EVAL,.8},{KEEP,0},{RECHECK,.5},{ADAPT,.1}},10,.8);return g;}

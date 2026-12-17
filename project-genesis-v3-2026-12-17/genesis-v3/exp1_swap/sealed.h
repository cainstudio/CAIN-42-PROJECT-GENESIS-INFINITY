// Problems of other kinds, used only for the final transfer test. No improver was compared on these before the plan was public.
#pragma once
#include "domains.h"
#include <array>
// kind 3: satisfy random logical constraints by local search. Artifact: 8 numbers steering which variable to flip.
struct Sat:Problem{u64 seed;int n=24,m;double bias;Sat(u64 s):seed(s){Rng r(mix(s,303));m=(int)(n*(3.4+0.9*r.u()));bias=0.5+0.35*r.u();}
 int dim()override{return 8;} G start()override{return G(8,0.5f);}
 void trials(const G&g,Rng&r,int T,vector<double>&out)override{out.clear();double p=g[0],wb=4*(g[1]-.5),wm=4*(g[2]-.5),wa=4*(g[3]-.5),wf=4*(g[4]-.5),p2=g[7];int tabu=(int)(g[5]*10),flips=60,restart=5+(int)(g[6]*80);
  vector<array<int,3>>c(m);vector<array<bool,3>>sg(m);vector<vector<pair<int,bool>>>occ(n);
  for(int t=0;t<T;t++){vector<char>sol(n),x(n);for(auto&v:sol)v=r.u()<bias;for(auto&o:occ)o.clear();
   for(int i=0;i<m;i++){bool good=false;while(!good){for(int j=0;j<3;j++){do c[i][j]=r.n(n);while((j>0&&c[i][j]==c[i][0])||(j>1&&c[i][j]==c[i][1]));sg[i][j]=r.u()<0.5;if((bool)sol[c[i][j]]==sg[i][j])good=true;}}for(int j=0;j<3;j++)occ[c[i][j]].push_back({i,sg[i][j]});}
   vector<int>tc(m),last(n,-99);auto init=[&]{for(auto&v:x)v=r.u()<0.5;for(int i=0;i<m;i++){tc[i]=0;for(int j=0;j<3;j++)tc[i]+=(bool)x[c[i][j]]==sg[i][j];}};init();bool done=false;
   for(int f=0;f<=flips;f++){int un=0,pick=-1;for(int i=0;i<m;i++)if(!tc[i]&&r.n(++un)==0)pick=i;if(!un){done=true;break;}if(f==flips)break;if(f&&f%restart==0){init();continue;}
    int b=-1;if(r.u()<p*p2)b=c[pick][r.n(3)];else{double bs=-1e18;for(int j=0;j<3;j++){int v=c[pick][j];int br=0,mk=0;for(auto&o:occ[v]){bool tr=(bool)x[v]==o.second;if(tr&&tc[o.first]==1)br++;if(!tr&&tc[o.first]==0)mk++;}double s=wb*br+wm*mk+wa*min(1.0,(f-last[v])/20.0)+wf*occ[v].size()/10.0+1e-3*r.u()-(f-last[v]<=tabu?3:0);if(s>bs)bs=s,b=v;}}
    for(auto&o:occ[b])tc[o.first]+=((bool)x[b]==o.second)?-1:1;x[b]^=1;last[b]=f;}
   out.push_back(done);}}
 double heldout(const G&g)override{Rng r(mix(seed,999));vector<double>o;trials(g,r,300,o);double s=0;for(double v:o)s+=v;return s/o.size();}};
// kind 4: order 14 jobs on one machine to cut weighted lateness. Artifact: 8 numbers forming the priority rule. Score: share of first-come cost removed.
struct Sched:Problem{u64 seed;double tight,spread,wp;Sched(u64 s):seed(s){Rng r(mix(s,404));tight=0.3+0.6*r.u();spread=0.2+0.8*r.u();wp=2*r.u();}
 int dim()override{return 8;} G start()override{return G(8,0.5f);}
 void trials(const G&g,Rng&r,int T,vector<double>&out)override{out.clear();const int J=14;double a[8];for(int i=0;i<8;i++)a[i]=4*(g[i]-.5);
  for(int t=0;t<T;t++){double p[J],w[J],d[J],tot=0;for(int i=0;i<J;i++){p[i]=1+r.n(20);w[i]=1+9*pow(r.u(),1+wp);tot+=p[i];}for(int i=0;i<J;i++)d[i]=max(p[i],tot*(1-tight)+tot*spread*(r.u()-.5));
   double tm=0,base=0,cost=0;for(int i=0;i<J;i++){tm+=p[i];base+=w[i]*max(0.0,tm-d[i]);}tm=0;bool u[J]={0};
   for(int k=0;k<J;k++){int b=-1;double bs=-1e18;for(int i=0;i<J;i++)if(!u[i]){double sl=d[i]-tm-p[i];double s=a[0]*w[i]/5+a[1]*p[i]/10+a[2]*w[i]/p[i]+a[3]*d[i]/tot+a[4]*sl/tot+a[5]*(sl<0)+a[6]*w[i]/p[i]*exp(-max(0.0,sl)/(10*(0.1+g[7])));if(s>bs)bs=s,b=i;}u[b]=true;tm+=p[b];cost+=w[b]*max(0.0,tm-d[b]);}
   out.push_back(base>0?max(0.0,min(1.0,1-cost/base)):1);}}
 double heldout(const G&g)override{Rng r(mix(seed,999));vector<double>o;trials(g,r,300,o);double s=0;for(double v:o)s+=v;return s/o.size();}};

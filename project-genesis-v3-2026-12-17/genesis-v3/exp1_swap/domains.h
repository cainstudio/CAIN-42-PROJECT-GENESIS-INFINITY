// Program-search problems. A world fixes which operations its hidden programs use at each position.
// The artifact is the search policy: a weight per (position, operation) and a length preference.
#pragma once
#include "core.h"
const int K=12,MAXL=4,ROWS=4,PDIM=K+3;
typedef uint32_t V; // one value: a 16-bit word, or eight octal digits for lists
static inline V rev16(V x){x=(x&0x5555)<<1|(x>>1&0x5555);x=(x&0x3333)<<2|(x>>2&0x3333);x=(x&0x0f0f)<<4|(x>>4&0x0f0f);return (x<<8|x>>8)&0xffff;}
static inline V bits(int o,V x){switch(o){case 0:return ~x&0xffff;case 1:return (x<<1|x>>15)&0xffff;case 2:return x<<3&0xffff;case 3:return x>>2;case 4:return x^0x5a5a;case 5:return (x<<8|x>>8)&0xffff;case 6:return (x+1)&0xffff;case 7:return x^x>>1;case 8:return rev16(x);case 9:return x&0x3ffc;case 10:return x*5&0xffff;default:return x|0x0101;}}
static inline V lists(int o,V x){ // 8 cells of 4 bits, values 0-15
 int a[8];for(int i=0;i<8;i++)a[i]=x>>(4*i)&15;
 switch(o){case 0:reverse(a,a+8);break;case 1:sort(a,a+8);break;case 2:rotate(a,a+1,a+8);break;case 3:for(int&v:a)v=(v+1)&15;break;case 4:for(int&v:a)v=2*v&15;break;case 5:for(int i=1;i<8;i++)a[i]=(a[i]+a[i-1])&15;break;case 6:swap(a[0],a[7]);break;case 7:{int m=*max_element(a,a+8);for(int&v:a)v=m-v;break;}case 8:for(int i=7;i>0;i--)a[i]=(a[i]-a[i-1])&15;break;case 9:for(int i=0;i<8;i+=2)swap(a[i],a[i+1]);break;case 10:for(int i=0;i<4;i++)a[i+4]=a[i];break;default:for(int&v:a)if(v&1)v=0;}
 V r=0;for(int i=0;i<8;i++)r|=(V)a[i]<<(4*i);return r;}
static inline V nums(int o,V x){const V M=997;switch(o){case 0:return (x+7)%M;case 1:return (x+M-50)%M;case 2:return x*3%M;case 3:return x*x%M;case 4:return (M-x)%M;case 5:return x/2;case 6:return x*10%M;case 7:return x%100;case 8:return x/10;case 9:return x<500?x:M-1-x;case 10:return (x*x+x)%M;default:return x^1;}}
static inline V app(int d,int o,V x){return d==0?bits(o,x):d==1?lists(o,x):nums(o,x);}
static V rnd(int d,Rng&r){return d==0?(V)r.n(65536):d==1?(V)r.next():(V)r.n(997);}
struct World:Problem{int d,N;u64 seed;double pr[K],pl[MAXL+1];
 World(int dom,u64 sd,int samples):d(dom),N(samples),seed(sd){Rng r(mix(sd,77+dom));
  {double t=0;for(int k=0;k<K;k++)t+=pr[k]=pow(r.u(),5)+0.002;for(int k=0;k<K;k++)pr[k]/=t;}
  double t=0;for(int l=0;l<=MAXL;l++){pl[l]=l<2?0:0.2+r.u();t+=pl[l];}for(double&x:pl)x/=t;}
 int dim()override{return PDIM;} G start()override{return G(PDIM,0.5f);}
 static int pick(const double*p,int n,Rng&r){double u=r.u();int i=0;while(i<n-1&&(u-=p[i])>=0)i++;return i;}
 // one task: 4 shown rows and 4 hidden rows made by a hidden program; solved if the first fitting program is right on the hidden rows
 void trials(const G&g,Rng&r,int tasks,vector<double>&out)override{out.clear();unsigned char op[256],ln[16];
  {double t=0,w[K],a=0;for(int k=0;k<K;k++)t+=w[k]=exp(8*(g[k]-0.5));int j=0;for(int k=0;k<K;k++){a+=w[k]/t;while(j<256&&(j+.5)/256<a)op[j++]=k;}while(j<256)op[j++]=K-1;}
  {double t=0,w[3],a=0;for(int l=0;l<3;l++)t+=w[l]=exp(6*(g[K+l]-0.5));int j=0;for(int l=0;l<3;l++){a+=w[l]/t;while(j<16&&(j+.5)/16<a)ln[j++]=l+2;}while(j<16)ln[j++]=MAXL;}
  for(int T=0;T<tasks;T++){V x[2*ROWS],y[2*ROWS];bool same=true;int tries=0;double ok=0;
   do{int l=pick(pl,MAXL+1,r),h[MAXL];for(int i=0;i<l;i++)h[i]=pick(pr,K,r);same=true;for(int i=0;i<2*ROWS;i++){x[i]=y[i]=rnd(d,r);for(int j=0;j<l;j++)y[i]=app(d,h[j],y[i]);if(i&&y[i]!=y[0])same=false;}}while(same&&++tries<20);
   for(int n=0;n<N;n++){u64 u=r.next();int l=ln[u&15];u>>=8;unsigned char h[MAXL];for(int i=0;i<l;i++,u>>=8)h[i]=op[u&255];
    bool f=true;for(int i=0;i<ROWS&&f;i++){V z=x[i];for(int j=0;j<l;j++)z=app(d,h[j],z);f=z==y[i];}
    if(f){for(int i=ROWS;i<2*ROWS&&f;i++){V z=x[i];for(int j=0;j<l;j++)z=app(d,h[j],z);f=z==y[i];}ok=f;break;}}
   out.push_back(ok);}}
 double heldout(const G&g)override{Rng r(mix(seed,999));vector<double>o;trials(g,r,500,o);double s=0;for(double v:o)s+=v;return s/o.size();}
 G truth(){G g(PDIM);for(int k=0;k<K;k++)g[k]=cl(0.9+log(sqrt(pr[k]))/8);for(int l=2;l<=MAXL;l++)g[K+l-2]=cl(0.9+log(pl[l])/6);return g;}};

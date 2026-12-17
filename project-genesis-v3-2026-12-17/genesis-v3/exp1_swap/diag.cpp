#include "meta.h"
#include <cstdio>
#include <vector>
using namespace std;
int main(){
  G p0=prog({{ANY,0.2},{TWEAK1,0.3},{EVAL,0.3}},2,0);
  G g0=I0(), g1=HAND();
  // 1) direct solver-improvement signal: mean episode gain of each improver on each domain
  printf("=== direct solver gain (mean over 40 worlds, B=2000, run=7) ===\n");
  for(int d=0;d<5;d++){
    for(auto p : vector<pair<const char*,G>>{{"P0",p0},{"I0",g0},{"HAND",g1}}){
      double s=0; for(int w=0;w<40;w++) s+=episode(p.second,d,mix(424242+d*1000+w,77),2000,7);
      printf("  %-5s d%d mean_gain=%+.4f\n",p.first,d,s/40);
    }
  }
  // 2) does meta improvement change the parent?
  printf("\n=== meta: improve(HAND, Meta(P0), M) for various M (innerB=2000) ===\n");
  for(int M : {50,200,500}){
    Meta m(p0,2000); Rng r(123); G s=improve(g1,m,M,r);
    printf("  M=%d -> %s\n",M,show(s).c_str());
  }
  printf("\n=== meta: improve(I0, Meta(P0), M) ===\n");
  for(int M : {50,200,500}){
    Meta m(p0,2000); Rng r(123); G s=improve(g0,m,M,r);
    printf("  M=%d -> %s\n",M,show(s).c_str());
  }
  // 3) raw episode spread: is the meta signal noisy?
  printf("\n=== episode spread: HAND improving P0 on 20 dev worlds (innerB=2000) ===\n");
  for(int w=0;w<20;w++){ printf("  w%d gain=%+.4f\n",w,episode(p0, w%2, mix(999,w),2000,7)); }
  return 0;
}

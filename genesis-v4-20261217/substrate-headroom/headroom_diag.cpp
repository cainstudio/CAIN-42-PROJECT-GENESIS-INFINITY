// GENESIS V4 Mission 1 — substrate headroom diagnostic (C++ toy).
// Re-confirms the flat-origin failure and sweeps candidate parents for a non-degenerate substrate.
// Reuses the frozen toy headers from genesis-v3-20261217/exp1_swap (unchanged).
#include "meta.h"
#include <cstdio>
#include <vector>
using namespace std;

static void report(const char* name, const G& g){
    printf("== %-12s %s\n", name, show(g).c_str());
    for(int d : {0,1,2,3,4}){
        vector<double> v = quality(g, d, 424242, 20, 2000);
        double m = avg(v), mn = v[0], mx = v[0], ss = 0;
        for(double x : v){ mn = min(mn,x); mx = max(mx,x); }
        for(double x : v){ double e = x-m; ss += e*e; }
        double sd = v.size()>1 ? sqrt(ss/(v.size()-1)) : 0.0;
        printf("  domain %d: mean=%+.4f  sd=%.4f  min=%+.4f  max=%+.4f  spread=%.4f\n", d, m, sd, mn, mx, mx-mn);
    }
    fflush(stdout);
}

int main(){
    printf("AGI: NOT ESTABLISHED  RSI: EXPERIMENTAL  LEVEL E: NOT ESTABLISHED\n");
    printf("episode = held-out solver gain of the improver on a fresh world (domains 0/1 = practice, 3/4 = transfer)\n\n");

    // 1. Re-confirm the frozen parent is flat.
    report("P0(frozen)", prog({{ANY,0.2},{TWEAK1,0.3},{EVAL,0.3}}, 2, 0));

    // 2. Candidate repaired parents with non-zero, non-ceiling gain.
    report("I0", I0());
    report("P_weak", prog({{BEST,0},{TWEAK1,.3},{EVAL,.3},{REPLACE,0}}, 2, 0));
    report("P_med",  prog({{BEST,0},{RANK,.4},{TWEAK1,.4},{EVAL,.4},{REPLACE,.3}}, 4, .4));
    report("P_rank", prog({{BEST,0},{RANK,.5},{TWEAKK,.3},{EVAL,.4},{KEEP,.5}}, 4, .3));
    return 0;
}

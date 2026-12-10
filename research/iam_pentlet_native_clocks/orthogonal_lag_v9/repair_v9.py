#!/usr/bin/env python3
"""Bounded pre-transfer relay repair: at most one existing grant moves per repair."""
from native_lag_v9 import *

def repair(pairs,opts,g):
    g=g.copy(); owner={r:i for i,r in g.items()}; swaps=0
    for i in range(len(pairs)):
        if i in g:continue
        for r in sorted(opts[i]):
            if r not in owner:
                g[i]=r;owner[r]=i;break
            j=owner[r]; free=opts[j]-owner.keys()
            if free:
                s=min(free);g[j]=s;owner[s]=j;g[i]=r;owner[r]=i;swaps+=1;break
    assert len(set(g.values()))==len(g) and all(r in opts[i] for i,r in g.items())
    return g,swaps

def main():
    for mode in ('base','direct','bank'):
        rng=Random(9109)
        totals=[0,0,0,0,0];worst=120
        for k in range(200):
            pairs=list(zip(range(120),rng.sample(range(120),120)))
            opts=candidates(pairs,mode);g=grants(pairs,opts,k);h,s=repair(pairs,opts,g);o=optimum(opts)
            assert len(g)<=len(h)<=o
            totals=[a+b for a,b in zip(totals,(len(g),len(h),o,s,len(h)==120))];worst=min(worst,len(h))
        print(mode,'200 full batches: initial/repaired/optimal/swaps/full repaired',totals,'worst repaired',worst)
if __name__=='__main__':main()

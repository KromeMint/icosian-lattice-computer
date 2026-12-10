#!/usr/bin/env python3
"""Adversarial shared relay and randomized disjoint-path controls."""
from concurrent_v26 import schedule,execute,routes,m
from random import Random
from itertools import combinations

rng=Random(26026)
def digits():return tuple(rng.randrange(-(1<<27),1<<27) for _ in range(8))
# Four distinct neighbors of a common relay; neither endpoint pair is orthogonal.
a=0
pairs=[(i,j) for i,j in combinations(sorted(m.v.N[a]),2) if j not in m.v.N[i]]
for p in pairs:
    for q in pairs:
        if len(set(p+q))==4:break
    else:continue
    break
jobs=[(*p,a,digits()),(*q,a,digits())]
fixed=schedule(jobs,8,2,False);flex=schedule(jobs,8,2,True)
assert len(fixed)==2 and len(flex)==1
assert execute(jobs,fixed,8)[0]==execute(jobs,flex,8)[0]
print('SHARED_RELAY',p,q,'fixed_ticks',sum(t for t,_ in fixed),'flex_ticks',sum(t for t,_ in flex))
checks=0;best=0
for _ in range(300):
    n=rng.randint(1,20);ends=rng.sample(range(240),2*n)
    jobs=[(i,j,rng.randrange(120),digits()) for i,j in zip(ends[::2],ends[1::2])]
    for bus in (1,8,16):
        ref,t0,_,_=execute(jobs,schedule(jobs,bus,1,False),bus)
        for lanes in (2,4,8):
            result,t,peak,_=execute(jobs,schedule(jobs,bus,lanes,True),bus)
            assert result==ref and t<=t0 and peak<=lanes
            checks+=len(jobs);best=max(best,peak)
print('RANDOM',300,'batches',checks,'parallel frame checks','peak',best)

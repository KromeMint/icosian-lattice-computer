#!/usr/bin/env python3
"""Exact joint physical clock offsets and distinct H6 portal assignment."""
from phase_v15 import *
from itertools import product
import numpy as np
from scipy.optimize import linear_sum_assignment


def optimize(bus=8, hop_first=False):
    duration=ceil(FRAME/bus)
    phases={walk(s,C,i):i for s in SEEDS for i in range(30)}
    # Offset o means physical vertex C^(t+o) seed. Only differences affect latency.
    # Each candidate is (sum of 8 elapsed times, hops, p, q, fiber, a, b).
    tables={}; choices={}; inf=10**8
    for s,d in links:
        tab=np.full((30,20),inf,dtype=np.int64); opts={}
        for f,vs in enumerate(fibers):
            for a in vs:
                if lane[a]!=d:continue
                for h in range(1,6):
                    b=walk(a,H,h)
                    if lane[b]!=s:continue
                    p,q=phases[a],phases[b]
                    for delta in range(30):
                        r=(q-p-delta)%30
                        lat=sum(next_phase(duration+h+j,r) for j in range(1,9))
                        # Lexicographic objective; 1000 exceeds the maximum aggregate hops,
                        # 10000 exceeds the maximum aggregate latency sum.
                        score=h*10000+lat if hop_first else lat*1000+h
                        v=(lat,h,p,q,f,a,b)
                        if score<tab[delta,f] or (score==tab[delta,f] and v<opts[delta,f]):
                            tab[delta,f]=score;opts[delta,f]=v
        tables[s,d]=tab;choices[s,d]=opts
    bestscore=inf;best=None;ties=0;baseline=None;count=0
    for tail in product(range(30),repeat=3):
        offsets=(0,)+tail
        delta=[(offsets[s]-offsets[d])%30 for s,d in links]
        mat=np.array([tables[k][j] for k,j in zip(links,delta)])
        rows,cols=linear_sum_assignment(mat)
        assert len(rows)==8 and max(mat[rows,cols])<inf
        score=int(mat[rows,cols].sum());count+=1
        if score<bestscore:bestscore=score;best=(offsets,delta,cols.copy());ties=1
        elif score==bestscore:ties+=1
        if not any(tail):baseline=score
    offsets,delta,cols=best
    out={k:choices[k][j,int(f)] for k,j,f in zip(links,delta,cols)}
    lat=sum(v[0] for v in out.values());hops=sum(v[1] for v in out.values())
    assert bestscore==(hops*10000+lat if hop_first else lat*1000+hops)
    print('bus',bus,'hop_first',hop_first,'registrations',count,'ties',ties,'offsets',offsets,'latency',lat/64,'hops',hops,'baseline_score',baseline)
    portals={}
    for (s,d),(cost,h,p,q,f,a,b) in out.items():
        p=(p-offsets[d])%30;q=(q-offsets[s])%30
        assert walk(SEEDS[d],C,(p+offsets[d])%30)==a and walk(SEEDS[s],C,(q+offsets[s])%30)==b
        assert walk(a,H,h)==b
        assert cost==sum(next_phase(p+duration+h+j,q)-p for j in range(1,9))
        portals[s,d]=(p,q,h,f,a,b)
        print((s,d),'fiber',f,'nodes',inv[a],inv[b],'physical phases',p,q,'hops',h,'mean',cost/8)
    return offsets,portals

if __name__=='__main__':
    for bus in (1,4,8,16,53):
        for hop_first in (False,True):optimize(bus,hop_first)

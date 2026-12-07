"""Actual golden-pair carrier labels for both parity branches.
This only verifies software address preservation, not device execution.
"""
from random import Random
from ratio_atlas import atlas
from weighted_factor import lanes_for,search
from carrier import clocks,tick,qneg
from lane_index import fold_lanes
from signed_square import allowed_phases
from benchmark_weighted import P20
import json
def run():
    C=clocks();assert len(C)==4 and len({v for orb in C for v in orb})==120
    for orb in C:
        for j,v in enumerate(orb):assert tick(v)==orb[(j+1)%30] and qneg(v)==orb[(j+15)%30]
    rng=Random(120530);checks=[0,0]
    for _ in range(80):
        k=rng.randrange(10,21);p=rng.randrange(1<<(k-1),1<<k)|1;q=rng.randrange(1<<(k-1),1<<k)|1;N=p*q
        for c in atlas(N,k,5):
            if not c.span:continue
            ls=lanes_for(c,16);ps=tuple((p,frozenset(allowed_phases(c.radicand,p))) for p in (7,11,13))
            leaves,_=fold_lanes(ls,ps,c.lo,c.hi,2,1)
            for r,h,j in leaves:
                parent=[l for l in ls if h%l.period==0 and r%l.period==l.residue]
                assert len(parent)==1 and h%120==0
                ca,ta=divmod(r%120,30);cb,tb=parent[0].address
                assert C[ca][ta]==C[cb][tb]
                checks[c.scale-1]+=1
    N=38817131738591566251460724341
    r=search(N,48,Q=7,primes=P20,fold=3,trace=True)
    assert r['status']=='FOUND'
    for t in r['trace']:
        assert t['a']**2-t['radicand']==t['signed_gap']
        c,j=t['clock'],t['phase'];t['golden_pair_vertex']=C[c][j]
    with open('weighted_native_trace.json','w') as f:json.dump(r,f,indent=2)
    print('PASS',checks,'weighted folded leaves (mixed parity, odd mean) retain actual native vertices; 120 ticks and antipodes')
if __name__=='__main__':run()

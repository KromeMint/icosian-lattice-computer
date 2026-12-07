"""Audit that every folded leaf retains its actual golden-pair carrier
vertex. Cross-clock transitions remain software addresses, not a device
routing or hardware timing claim.
"""
from random import Random
from carrier import clocks,tick,qneg,vertices
from compressed_phase import phase_classes
from lane_index import fold_lanes,search
from signed_square import allowed_phases
from benchmark_compression import PRIMES
import json
def run():
    C=clocks()
    assert len(C)==4 and len({v for orb in C for v in orb})==120
    for orb in C:
        for i,v in enumerate(orb):
            assert tick(v)==orb[(i+1)%30] and qneg(v)==orb[(i+15)%30]
    rng=Random(120430);checked=0
    for _ in range(150):
        N=rng.getrandbits(80)|1;e=rng.randrange(3,65)
        lanes,_=phase_classes(N,e)
        ps=tuple((p,frozenset(allowed_phases(N,p))) for p in (7,11,13))
        lo=rng.randrange(1<<36);hi=lo+rng.randrange(1,1<<24)
        leaves,_=fold_lanes(lanes,ps,lo,hi,2,1000)
        for r,h,j in leaves:
            parents=[l for l in lanes if h%l.period==0 and r%l.period==l.residue]
            assert len(parents)==1 and h%120==0
            c,t=divmod(r%120,30)
            pc,pt=parents[0].address
            assert C[c][t]==C[pc][pt] and C[c][t] in vertices()
            checked+=1
    N=9310009137096905801
    a=search(N,32,64,PRIMES,first=True,trace=True)
    for row in a['trace']:
        c,t=row['clock'],row['phase'];row['golden_pair_vertex']=C[c][t]
    with open('native_trace.json','w') as f:json.dump(a,f,indent=2)
    print('PASS',checked,'folded leaves retained the exact native carrier vertex; 120 ticks and antipodes.')
if __name__=='__main__':run()

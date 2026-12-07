"""Constructed affine-core plus nonaffine interactions: independent seed recurrence."""
from random import Random
from pathlib import Path
import json,csv
from bench_orbit import parity_clauses
from orbit_stream import solve_orbit
from solver import witness_ok
from itertools import product

def mixed_core(n,d=2,seed=347):
    # General recurrence x_i = x_(i-d) xor x_(i-1) xor b.
    # d initial seed bits determine all later variables. d>=2.
    r=Random(seed+n+d)
    offsets=[r.randrange(2) for _ in range(d,n)]
    cs=[c for i,b in enumerate(offsets,d) for c in parity_clauses((i-d+1,i,i+1),b)]
    nonlinear=[(1,2,n),(-1,-2,n-1)]
    cs+=nonlinear
    ref=0
    for seedbits in product((0,1),repeat=d):
        a=list(seedbits)
        for i,b in enumerate(offsets,d):a.append(a[i-d]^a[i-1]^b)
        if witness_ok(nonlinear,a):ref+=1
    return cs,ref

def run():
    root=Path(__file__).parent/'results';rs=[];rows=[]
    for n,d in ((64,2),(256,2),(1024,2),(1024,8),(1024,12)):
        cs,ref=mixed_core(n,d)
        out=solve_orbit(n,cs,core_width=16)
        assert out.count==ref and out.stats.projection_used==1
        assert out.stats.projection_rank==n-d and out.stats.projection_patterns==1<<d
        s=out.stats
        rows.append(dict(n=n,clauses=len(cs),free=d,rank=s.projection_rank,patterns=s.projection_patterns,word_bits=s.projection_word_bits,status=out.status,count=out.count,reference=ref,work=s.work,elapsed_ms=s.elapsed_ms))
        rs.append(dict(n=n,clauses=cs,reference=ref,result=out.as_dict()))
        print(rows[-1],flush=True)
    (root/'core_benchmark.json').write_text(json.dumps(rs,indent=2)+'\n')
    with (root/'core_benchmark.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print('ALL MIXED CORE PROJECTIONS VERIFIED')

if __name__=='__main__':run()

from random import Random
from math import isqrt
from overlap_plan import plan,overlap_cells
from paired_projection import masks
from weighted_factor import certificate
from weighted_scan import scan
from ratio_atlas import atlas
from fractions import Fraction
from pathlib import Path
import json
rng=Random(2026120707);counts=dict(inputs=0,old_cells=0,new_cells=0,old_span=0,new_span=0)
primes=(7,11,13,17)
for k in (3,4,5,6,8,10,12):
    L,H=1<<(k-1),(1<<k)-1
    for i in range(60):
        N=(rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1) if i%2 else rng.randrange(L*L,H*H+1)|1
        expected={(p,N//p) for p in range(L,min(H,isqrt(N))+1) if N%p==0 and N//p<=H}
        found=set()
        old=[c for c in atlas(N,k,9) if c.span]
        P=plan(N,k,9,primes,12,2)
        counts['inputs']+=1;counts['old_cells']+=len(old);counts['new_cells']+=len(P)
        counts['old_span']+=sum(c.span for c in old);counts['new_span']+=sum(c.span for _,c,_,_ in P)
        for _,c,ls,_ in P:
            z=scan(c.radicand,c.lo,c.hi,ls,lambda x,y:certificate(N,k,c,x,y),
                   e=12,primes=primes,prime_masks=masks(N,k,c,primes,False),fold=2,fold_min=2)
            assert z['status']=='EXACT'
            found.update(z['factors'])
        assert found==expected,(N,k,found,expected)
print('PASS overlap-plan complete enumeration',counts)
for r in json.loads(Path('inputs.json').read_text()):
    from paired_projection import plan as oldplan
    from benchmark_fresh import P24
    N,k=r['N'],r['k']
    P=plan(N,k,63,P24,64,4);O=oldplan(N,k,63,P24,64,4)
    A={(c.m,c.n):(c.lo,c.hi,ls,idx) for _,c,ls,idx in P if idx}
    B={(c.m,c.n):(c.lo,c.hi,ls,idx) for _,c,ls,idx in O if idx}
    assert set(A)<=set(B)
    print(r['trial'],'old',len(B),'new',len(A),'same',A==B)

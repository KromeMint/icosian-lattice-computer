from random import Random
from ratio_atlas import atlas
from paired_projection import lanes_for,masks
from weighted_factor import certificate
from weighted_scan import scan as old
from weighted_scan_cached import scan as new
from math import isqrt
rng=Random(2026120756);count=0
for k in (6,8,10,12,16,20):
    for j in range(60):
        p=rng.randrange(1<<(k-1),1<<k)|1;q=rng.randrange(1<<(k-1),1<<k)|1
        N=p*q
        for c in atlas(N,k,7):
            if not c.span:continue
            ls=lanes_for(N,k,c,32,False);ps=(7,11,13,17)
            M=masks(N,k,c,ps,False)
            args=dict(primes=ps,prime_masks=M,fold=4,fold_min=2,trace=True,window=0)
            f=lambda x,y:certificate(N,k,c,x,y)
            a,b=old(c.radicand,c.lo,c.hi,ls,f,**args),new(c.radicand,c.lo,c.hi,ls,f,**args)
            for z in ('status','factors','indexed_span','checks','covered_span','trace','fold_nodes','folded_classes','survivors'):
                assert a.get(z)==b.get(z),(z,N,c,a,b)
            count+=1
print('PASS',count,'cached vs original exact window traces, status, counters and factors')

from ratio_atlas import atlas
from paired_projection import masks as old
from field_masks import masks as new
from benchmark_fresh import P24
from random import Random
from pathlib import Path
from time import perf_counter
import json
rng=Random(2026120756);count=0
for k in (5,8,10,14,20):
 for i in range(40):
    p=rng.randrange(1<<(k-1),1<<k)|1;q=rng.randrange(1<<(k-1),1<<k)|1
    for c in atlas(p*q,k,15):
        a=old(p*q,k,c,P24,False);b=new(p*q,k,c,P24,False)
        assert a==b
        count+=len(a)
print('PASS',count,'prime-mask comparisons, including nonunit N fallback')
r=json.loads(Path('blind_input.json').read_text());N,k=r['N'],r['k'];C=atlas(N,k,127);primes=P24+(107,109,113,127)
# Compare identical complete atlas passes, not whole factorization.
t=perf_counter();a=[old(N,k,c,primes,False) for c in C];t0=perf_counter()-t
t=perf_counter();b=[new(N,k,c,primes,False) for c in C];t1=perf_counter()-t
assert a==b
print('PASS',sum(map(len,a)),'wide-input masks equal; old',t0,'new',t1,'speedup',t0/t1)

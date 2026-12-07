"""Exact prime-unit closed form for paired-cofactor masks.

This is the v0.6 prime-field equivalence implemented as a cache key.
For nonunit N or a promised input class use the original enumerator.
No use of the hidden factors.
"""
from functools import lru_cache
from paired_projection import projection
from compressed_phase import prime_ok

@lru_cache(maxsize=16384)
def field_mask(C,p,weight_vanishes):
    if weight_vanishes:return frozenset(range(1,p))
    sq={x*x%p for x in range(p)}
    return frozenset(x for x in range(p) if (x*x-C)%p in sq)

def masks(N,k,cell,primes,promise=False):
    out=[]
    for p in primes:
        if promise or N%p==0 or not prime_ok(p) or p==2:
            S=projection(N,cell.m,cell.n,cell.scale,p,k,promise)
        else:
            S=field_mask(cell.radicand%p,p,cell.m*cell.n%p==0)
        out.append((p,S))
    return tuple(out)

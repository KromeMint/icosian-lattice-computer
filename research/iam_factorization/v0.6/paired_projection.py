"""Exact cofactor projection, optionally under an explicitly supplied
two-sided prime-neighbour promise. No hidden factor input."""
from math import gcd
from functools import lru_cache
from fractions import Fraction
from compressed_phase import prime_ok
from weighted_factor import lanes_for as square_lanes
from ratio_atlas import atlas

@lru_cache(maxsize=4096)
def pairs(N,M):
    """All odd product pairs (P,Q) mod M, with parity imposed when M even."""
    out=[]
    for p in range(M):
        if M%2==0 and p%2==0:continue
        g=gcd(p,M)
        if N%g:continue
        h=M//g
        q0=(N//g)*pow(p//g,-1,h)%h if h>1 else 0
        for q in range(q0,M,h):
            if M%2 or q%2:out.append((p,q))
    return tuple(out)

def promise_mask(M,k):
    """Necessary residue conditions for p=12t-1, p-1=2r, p,r,t prime.
    The bound guard avoids excluding the exceptional small primes."""
    forbidden=[l for l in range(5,M+1) if M%l==0 and prime_ok(l) and (1<<(k-1))>12*l]
    return lambda p: (M%4!=0 or p%4==3) and (M%3!=0 or p%3==2) and all(p%l not in (0,1,l-1) for l in forbidden)

@lru_cache(maxsize=16384)
def projection(N,m,n,s,M,k,promise=False):
    """x=(mp+nq)/s mod M; division done at lifted modulus s*M."""
    H=s*M
    f=promise_mask(H,k) if promise else lambda p:True
    return frozenset(((m*p+n*q)//s)%M for p,q in pairs(N%H,H)
                     if f(p) and f(q) and (m*p+n*q)%s==0)

def masks(N,k,cell,primes,promise):
    return tuple((l,projection(N,cell.m,cell.n,cell.scale,l,k,promise)) for l in primes)

def lanes_for(N,k,cell,e,promise):
    S=projection(N,cell.m,cell.n,cell.scale,120,k,promise)
    return tuple(l for l in square_lanes(cell,e) if l.residue%120 in S)

def plan(N,k,Q,primes,e,fold,promise=False):
    plans=[]
    for c in atlas(N,k,Q):
        if not c.span:continue
        ls=lanes_for(N,k,c,e,promise)
        idx=sum(max(0,(c.hi-l.residue)//l.period+(l.residue-c.lo)//l.period+1) for l in ls)
        est=Fraction(idx)
        all_masks=masks(N,k,c,primes,promise)
        if any(not S for _,S in all_masks):
            ls=();idx=0;est=Fraction(0)
        for p,S in sorted(all_masks)[:fold]:
            est*=Fraction(len(S),p)
        plans.append((est,c,ls,idx))
    return sorted(plans,key=lambda t:(t[0],t[1].span,t[1].m,t[1].n))

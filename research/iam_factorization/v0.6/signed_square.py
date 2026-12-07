"""Exact sum/difference search with H30/120 residue lanes and finite differences.
This is a wheel-filtered Fermat search, not a general fast factoring claim.
"""
from math import isqrt,gcd
from time import perf_counter
from bisect import bisect_left
from paired_wheel import bounds
from functools import lru_cache

@lru_cache(maxsize=16)
def squares(m):return frozenset(x*x%m for x in range(m))

def allowed_phases(N,m):
    qr=squares(m)
    return tuple(a for a in range(m) if (a*a-N)%m in qr)

def search(N,k,m=120,limit=500000,trace=False,projected=False,first=False):
    if N<=0 or not N&1 or m<1:raise ValueError("positive odd N and modulus required")
    start=perf_counter();B=bounds(N,k);sol=[];checks=0;sample=[]
    if not B:return dict(status='EXACT',factors=[],checks=0,possible=0,phase_slots=0,elapsed_s=perf_counter()-start)
    pmin,pmax,qmin,qmax=B
    amin=isqrt(N);amin+=amin*amin<N
    # u=(p+N/p)/2 is decreasing on 0<p<=sqrt(N).
    amax=(pmin*pmin+N)//(2*pmin)
    possible=max(0,amax-amin+1)
    R=paired_phase_projection(N,m) if projected else allowed_phases(N,m);prep=perf_counter()-start
    def ret(status):
        return dict(status=status,factors=sorted(sol),checks=checks,possible=possible,
                    phase_slots=len(R),modulus=m,prep_s=prep,elapsed_s=perf_counter()-start,trace=sample)
    if not R:return ret('EXACT')
    jumps=tuple((R[(j+1)%len(R)]-r)%m or m for j,r in enumerate(R))
    base,r=divmod(amin,m);j=bisect_left(R,r)
    if j==len(R):base+=1;j=0
    a=base*m+R[j];D=a*a-N
    while a<=amax:
        if checks>=limit:return ret('UNKNOWN_BUDGET')
        checks+=1;b=isqrt(D)
        if b*b==D:
            p,q=a-b,a+b
            if pmin<=p<=pmax and qmin<=q<=qmax:
                assert p*q==N
                sol.append((p,q))
                if first:return ret("FOUND")
        h=jumps[j]
        if trace and len(sample)<64:
            assert D==a*a-N
            addr=a%120;sample.append(dict(u=a,signed_gap=D,clock=addr//30,phase=addr%30,jump=h))
        D+=h*(2*a+h);a+=h;j=(j+1)%len(R)
    return ret('EXACT')

def paired_phase_projection(N,m):
    """Project exact product lifts modulo 2m to the mean modulo m.
    m even: division by two is well defined after keeping doubled modulus.
    """
    if m%2:raise ValueError("even phase modulus required")
    qr={v*v%(2*m) for v in range(m)}
    return tuple(u for u in range(m) if (u*u-N)%(2*m) in qr)

"""Deterministic lift scales derived only from public small prime ranks."""
from math import gcd,lcm,isqrt
from functools import lru_cache
from golden import fib_pair,epsilon

def trial_factors(n):
    d=2
    while d*d<=n:
        if n%d==0:
            yield d
            while n%d==0:n//=d
        d+=1
    if n>1:yield n

def primes(count):
    ps=[];n=2
    while len(ps)<count:
        if all(n%p for p in ps if p*p<=n):ps.append(n)
        n+=1
    return ps

def rank_small(p):
    if p==2:return 3
    if p==5:return 5
    r=p-epsilon(p)
    for d in trial_factors(r):
        while r%d==0 and fib_pair(r//d,p)[0]==0:r//=d
    assert fib_pair(r,p)[0]==0
    assert all(fib_pair(r//d,p)[0]!=0 for d in trial_factors(r))
    return r

@lru_cache(None)
def scale(name):
    if name=='identity':periods=[1]
    elif name=='clock30':periods=list(range(1,31))
    elif name=='prime200':periods=[rank_small(p) for p in primes(200)]
    else:raise ValueError('unknown scale')
    m=lcm(*periods)
    factors=sorted(set(d for r in periods for d in trial_factors(r)))
    return m,tuple(factors)

def strip_full(N,j,m,factors):
    """Input: gcd(F_(mj),N)=N at FIRST lifted collision.
    Return a proper gcd, or common original prime rank.
    """
    for p in factors:
        while m%p==0:
            d=gcd(fib_pair((m//p)*j,N)[0],N)
            if 1<d<N:return dict(factor=d,witness_gap=(m//p)*j)
            if d==N:m//=p
            else:break
    return dict(common_rank=m*j)

from lift_atlas import *
from window_fold import first_nonunit,coefficients,Collision
from golden_fold import ordered_product,powg
from engine import solve
from math import gcd,isqrt
from random import Random
from collections import Counter
rng=Random(20261208)
ct=0
for p in primes(2000):
    if p in (2,5):continue
    L=rank_small(p);K=(p-epsilon(p))//L
    for m in (1,2,3,5,6,24,30,120,1080,scale('clock30')[0],scale('prime200')[0]):
        d=L//gcd(L,m)
        assert fib_pair(m*d,p)[0]==0
        assert all(fib_pair(m*(d//q),p)[0]!=0 for q in trial_factors(d))
        assert d*K*gcd(L,m)==p-epsilon(p)
        assert d<=(p+1)//gcd(m,2)
        ct+=1
print('PASS',ct,'exact prime rank/orbit contractions and complete-bound checks',flush=True)
ct=0
for _ in range(600):
    N=rng.randrange(3,20000)
    if gcd(N,5)>1:continue
    m=rng.choice([1,2,3,7,12,24,30,120,scale('clock30')[0],scale('prime200')[0]])
    s=rng.randrange(1,30)
    expected=next(((j,gcd(fib_pair(m*j,N)[0],N)) for j in range(1,s+1) if gcd(fib_pair(m*j,N)[0],N)>1),None)
    try:P=list(reversed(list(coefficients(N,s,m=m))))
    except Collision as e:assert expected==(e.gap,e.d)
    else:
        assert expected is None
        assert P==ordered_product(s,powg((-1%N,-1%N),m,N),N,'python')
    B=rng.randrange(1,100)
    expected=next(((j,gcd(fib_pair(m*j,N)[0],N)) for j in range(1,B+1) if gcd(fib_pair(m*j,N)[0],N)>1),None)
    r=first_nonunit(N,B,'gmp',max_width=rng.randrange(1,12),tile_rows=rng.randrange(1,8),m=m)
    got=(r['gap'],r['gcd']) if 'gap' in r else None
    assert got==expected,(N,m,B,r,expected)
    ct+=1
print('PASS',ct,'lifted coefficient and window checks against direct exact recurrence',flush=True)
for name in ('identity','clock30','prime200'):
    methods=Counter()
    for n in range(2,20001):
        prime=all(n%d for d in range(2,isqrt(n)+1))
        r=solve(n,lift=name)
        assert r['status']==('PRIME' if prime else 'FACTOR'),r
        if not prime:assert r['factor']*r['cofactor']==n
        if n%2 and n%5:
            m=r['m']
            for j in range(1,r['examined_lifted_prefix']+1):
                assert gcd(fib_pair(m*j,n)[0],n)==1
        methods[r['method']]+=1
    print('PASS',name,dict(methods),flush=True)

from recursive_lift import *
from golden_fold import ordered_product
from window_fold import first_nonunit,coefficients,Collision
from engine import solve
from random import Random
from collections import Counter
from math import isqrt
rng=Random(20261208)
count=0
for N in (7,21,77,121,4181,5777,10**30+39):
    a=Atlas(N)
    for k in (1,3,5,10,20,50,100,200,400,800):
        old=a.m;oldphi=a.phi;t=a.extend(k)
        assert a.m==old*t and a.phi==powg(oldphi,t,N)
        assert a.phi==powg((0,1),a.m,N)
        s=a.seeds();assert s['fm']==fib_pair(a.m,N)[0]
        assert s['g']==powg((-1%N,-1%N),a.m,N)
        count+=1
print('PASS',count,'exact recursive atlas state transitions',flush=True)
count=0
for _ in range(700):
    N=rng.randrange(3,40000)
    if N%5==0:continue
    a=Atlas(N);a.extend(rng.randrange(1,40));certs=[]
    for stage in range(3):
        a.extend(a.count+10)
        B=rng.randrange(1,70)
        expected=next(((j,gcd(fib_pair(a.m*j,N)[0],N)) for j in range(1,B+1) if gcd(fib_pair(a.m*j,N)[0],N)>1),None)
        C=min(B,carry_prefix(a.m,certs))
        assert expected is None or C<expected[0]
        r=first_nonunit(N,B,'gmp',max_width=rng.randrange(1,12),tile_rows=rng.randrange(1,8),m=a.m,seeds=a.seeds(),prefix=C)
        got=(r['gap'],r['gcd']) if 'gap' in r else None
        assert got==expected,(N,a.m,B,r,expected)
        certs.append((a.m,r['prefix']))
        count+=1
print('PASS',count,'recursive lifted window/prefix transport checks',flush=True)
methods=Counter()
for n in range(2,20001):
    truth=all(n%d for d in range(2,isqrt(n)+1))
    r=solve(n,base_atlas=12,max_width=64)
    assert r['status']==('PRIME' if truth else 'FACTOR'),r
    if not truth:assert r['factor']*r['cofactor']==n
    methods[r['method']]+=1
print('PASS 19999 complete classifications',dict(methods),flush=True)
# Force multiple stages with a small base atlas, narrow caps, and direct prefix checks.
count=0
for _ in range(1300):
    n=rng.randrange(3,200000);r=solve(n,max_width=rng.randrange(1,9),
          max_gaps=rng.randrange(1,50),base_atlas=rng.randrange(1,20),cycles_cap=4)
    for s in r['stages']:
        m=int(s['m_hex'],16)
        assert all(gcd(fib_pair(m*j,n)[0],n)==1 for j in range(1,s['examined_prefix']+1))
    if r['status']=='FACTOR':assert r['factor']*r['cofactor']==n
    if r['status']=='PRIME':assert all(n%d for d in range(2,isqrt(n)+1))
    count+=1
print('PASS',count,'bounded variants',flush=True)

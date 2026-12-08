from envelope import *
from engine import solve
from math import lcm
from random import Random
rng=Random(90205)
for N in (7,21,77,121,4181,5777,10**30+39):
    a=Envelope(N,1000)
    for W in (1,2,3,5,10,30,100,200,500,1000):
        a.extend(W);m=lcm(*range(1,W+1));assert m==a.m()
        assert a.phi==powg((0,1),m,N)
        assert a.seeds()['fm']==fib_pair(m,N)[0]
print('PASS 70 exact recursive LCM envelope states',flush=True)
for n in range(2,10001):
    truth=all(n%d for d in range(2,isqrt(n)+1))
    r=solve(n,max_width=64)
    assert r['status']==('PRIME' if truth else 'FACTOR'),r
    if not truth:assert r['factor']*r['cofactor']==n
print('PASS 9999 complete classifications',flush=True)
for _ in range(1000):
    n=rng.randrange(3,100000);W=rng.randrange(1,100);B=rng.randrange(1,100)
    r=solve(n,max_width=W,max_gaps=B)
    if r['status']=='FACTOR':assert r['factor']*r['cofactor']==n
    if r['status']=='PRIME':assert all(n%d for d in range(2,isqrt(n)+1))
    if r['stages']:
        s=r['stages'][-1];a=Envelope(n,s['period_envelope']);a.extend(s['period_envelope']);m=a.m()
        assert all(gcd(fib_pair(m*j,n)[0],n)==1 for j in range(1,s['examined_prefix']+1))
print('PASS 1000 bounded variants and exact reported prefixes',flush=True)

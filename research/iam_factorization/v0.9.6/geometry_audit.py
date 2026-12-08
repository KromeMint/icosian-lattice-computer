"""Exact catalogue validation, plus finite-field sign and rank census."""
from geometry import *
from carrier import qmul,vertices,h24
from plane_fold import Plane
from math import gcd
from collections import Counter
import json
from pathlib import Path

V=set(vertices());H=set(h24())
assert len(V)==120 and len(H)==24
for p in V:
    for q in V:assert qmul(p,q) in V
for p in H:
    for q in H:assert qmul(p,q) in H
rows=catalogue()
print('PASS 14400 full carrier products, 576 H24 products')
print('rational plane count (fixed first vertex)',sum(r['count'] for r in rows),
      'H24',sum(r['h24_count'] for r in rows))
# Any rotation has rational trace; a finite-order rotation in a
# quadratic field has integral trace. Nonintegral trace proves infinite order.
for r in rows:
    s,D=r['s'],r['D'];num=2*(s*s-D);den=s*s+D
    order=finite_order(s,D)
    assert (num%den==0)==(order is not None)
print('PASS rational trace distinguishes the 3 finite classes from 10 infinite classes')
def prime_list(limit):
    sieve=bytearray(b'\1')*(limit+1);sieve[:2]=b'\0\0'
    for q in range(2,isqrt(limit)+1):
        if sieve[q]:sieve[q*q:limit+1:q]=b'\0'*((limit-q*q)//q+1)
    return [p for p in range(2,limit+1) if sieve[p]]
def sign(p,D):
    r=pow(-D%p,(p-1)//2,p);return 1 if r==1 else -1
def get_rank(p,s,D):
    r=p-sign(p,D);R=Plane(p,D);alpha=(s%p,1)
    # Strip divisors of p +/- 1, independent of the folded kernel.
    d=2;left=r
    while d*d<=left:
        if left%d==0:
            while left%d==0:left//=d
            while r%d==0 and R.pow(alpha,r//d)[1]==0:r//=d
        d+=1
    if left>1:
        while r%left==0 and R.pow(alpha,r//left)[1]==0:r//=left
    assert R.pow(alpha,r)[1]==0
    return r
counts=Counter();all_ps=[]
for p in prime_list(5000):
    if any(gcd(2*D*(s*s+D),p)>1 for s,D in arms()):continue
    signs=[sign(p,D) for _,D in arms()]
    ranks=[get_rank(p,s,D) for s,D in arms()]
    assert all((p-e)%r==0 for e,r in zip(signs,ranks))
    golden_sign=1 if p%5 in (1,4) else -1
    counts['primes']+=1
    counts['both_signs']+=len(set(signs))==2
    counts['opposite_golden_sign']+=-golden_sign in signs
    counts['distinct_ranks']+=len(set(ranks))>1
    all_ps.append(dict(p=p,signs=signs,ranks=ranks))
print('PASS exact plane orders on',counts)
Path('geometry_census.json').write_text(json.dumps(dict(counts=counts,primes=all_ps),separators=(',',':'))+'\n')

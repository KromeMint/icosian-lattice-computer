"""Exact prime-field calibration; all eligible primes <=4096, not test-factor selected."""
from branch_lift import REL,traces,mod
from twin_fold import Ring
from cross_phase import tpower
from prime_kernel import primes_through
from math import gcd,isqrt
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter
import json
@lru_cache(None)
def factors(n):
    out=[]
    for p in primes_through(isqrt(n)):
        if p*p>n:break
        if n%p==0:
            out.append(p)
            while n%p==0:n//=p
    if n>1:out.append(n)
    return out
def rank(t,p):
    a=mod(t,p);R=Ring(p,(0,0))
    if p%5 in (1,4):b=p*p-1
    else:
        d=R.knorm(R.ks(R.km(a,a),(4,0)))
        b=p*p-(1 if d==0 or pow(d,(p-1)//2,p)==1 else -1)
    fs=factors(b);r=b
    assert tpower(R,a,r)==(2%p,0)
    for q in fs:
        while r%q==0 and tpower(R,a,r//q)==(2%p,0):r//=q
    assert tpower(R,a,r)==(2%p,0) and all(r%q or tpower(R,a,r//q)!=(2%p,0) for q in fs)
    return r
if __name__=='__main__':
    start=perf_counter();P=[p for p in primes_through(4096) if p>5];out=[]
    for i,v in enumerate(REL):
        t,u=traces(v);m,n,s=v['m'],v['n'],v['sign'];rows=[];counts=Counter()
        for p in P:
            if any(x.denominator%p==0 for z in (t,u) for x in z):continue
            a,b=rank(t,p),rank(u,p)
            k=1 if s==1 else 2
            assert a//gcd(a,k*m)==b//gcd(b,k*n)
            if m==2 and n==1 and s==1:assert b==a//gcd(a,2)
            d=gcd(a,b);ratio=(a//d,b//d);counts[ratio]+=1
            rows.append(dict(p=p,split=p%5 in (1,4),rank_t=a,rank_u=b,ratio=ratio))
        out.append(dict(relation=i,source=v,rows=rows,counts=[(a,b,n) for (a,b),n in sorted(counts.items())]))
        print('relation',i,'ranks',len(rows),'ratio counts',dict(counts),flush=True)
    Path('rank_branch_audit.json').write_text(json.dumps(out,separators=(',',':')))
    print('seconds',perf_counter()-start,'rank pairs',sum(len(x['rows']) for x in out),flush=True)

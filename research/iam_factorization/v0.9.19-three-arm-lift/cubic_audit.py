"""Resolve all three literal arms of the exact cubic trace family."""
from fractions import Fraction as F
from pathlib import Path
from math import gcd,isqrt
from collections import Counter
from functools import lru_cache
from time import perf_counter
from twin_fold import Ring,ONE
from cross_phase import tpower
from prime_kernel import primes_through
import json
TR=((F(1,2),F(0)),(F(-1),F(3,2)),(F(1,2),F(-3,2)))
@lru_cache(None)
def fs(n):
    a=n;out=[]
    for p in primes_through(isqrt(n)):
        if p*p>a:break
        if a%p==0:
            out.append(p)
            while a%p==0:a//=p
    if a>1:out.append(a)
    return out
def rank(R,t):
    p=R.N
    if p%5 in (1,4):B=p*p-1
    else:
        d=R.knorm(R.ks(R.km(t,t),(4,0)))
        B=p*p-(1 if d==0 or pow(d,(p-1)//2,p)==1 else -1)
    k=B;assert tpower(R,t,k)==(2%p,0)
    for q in fs(B):
        while k%q==0 and tpower(R,t,k//q)==(2%p,0):k//=q
    assert tpower(R,t,k)==(2%p,0) and all(k%q or tpower(R,t,k//q)!=(2%p,0) for q in fs(B))
    return k
def mod(t,p):return tuple(x.numerator*pow(x.denominator,-1,p)%p for x in t)
def cubic_states(n):
    # gamma²=-15, z=(1+gamma)/4, omega=(-1-sqrt(5)*gamma/5)/2.
    R=Ring(n,(15,0));z=(pow(4,-1,n),0,pow(4,-1,n),0)
    w=( -pow(2,-1,n)%n,0,pow(10,-1,n),-2*pow(10,-1,n)%n)
    assert R.norm(z)==R.norm(w)==(1,0)
    assert R.power(w,3)==ONE and w!=ONE
    X=[z,R.mul(z,w),R.mul(z,R.power(w,2))]
    assert X[2]==R.mul(X[1],w) and X[0]==R.mul(X[2],w)
    assert tuple(R.ka(x[:2],x[:2]) for x in X)==tuple(mod(t,n) for t in TR)
    return R,z,w,X
if __name__=='__main__':
    t=perf_counter();rows=[];counts=Counter()
    for p in primes_through(4096):
        if p<=5:continue
        R,z,w,X=cubic_states(p)
        ts=tuple(R.ka(x[:2],x[:2]) for x in X);assert len(set(tpower(R,a,3) for a in ts))==1
        allr=[rank(R,a) for a in ts]
        assert allr[1]==allr[2]
        st=dict(p=p,split=p%5 in (1,4),joint_ranks=allr)
        if st['split']:
            roots=[q for q in range(p) if (q*q-q-1)%p==0];assert len(roots)==2
            emb=[]
            for q in roots:
                rr=[rank(R,((a[0]+a[1]*q)%p,0)) for a in ts]
                g=gcd(gcd(*rr[:2]),rr[2]);ratio=tuple(x//g for x in rr)
                counts[('split',ratio)]+=1;emb.append(dict(phi=q,ranks=rr,ratio=ratio))
            from math import lcm
            assert [lcm(*(r['ranks'][i] for r in emb)) for i in range(3)]==allr
            st['embeddings']=emb
        else:
            g=gcd(gcd(*allr[:2]),allr[2]);counts[('inert',tuple(x//g for x in allr))]+=1
        rows.append(st)
    print('primes',len(rows),'rank patterns',dict(counts),'seconds',perf_counter()-t,flush=True)
    Path('cubic_rank_results.json').write_text(json.dumps(dict(rows=rows,counts=[(k,r,c) for (k,r),c in sorted(counts.items())]),separators=(',',':')))

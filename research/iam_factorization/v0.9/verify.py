"""Independent exact validation. Only the test oracle uses known factors."""
from collections import Counter
from math import gcd,isqrt
from random import Random
from engine import solve,row_address
from golden import (fib_pair,exact_bounded_rank,signature,norm,shift,overlap,
                    conjugate,direction,inverse_shift)
from polyfold import mul,make_tree,evaluate
from packed_backend import packed_product,validate_backend
from carrier import clocks,vertices,qneg

def sieve(B):
    p=bytearray(b'\x01')*(B+1);p[:2]=b'\x00\x00'
    for d in range(2,isqrt(B)+1):
        if p[d]:p[d*d::d]=bytes((B-d*d)//d+1)
    return p

def oracle_rank(p):
    a,b,k=0,1,0
    while True:
        a,b=b,(a+b)%p;k+=1
        if a==0:return k

def check(result,truth):
    n=result['N'];s=result['status']
    if s=="FACTOR":
        assert not truth
        d=result['factor'];assert 1<d<n and d*result['cofactor']==n
        if result['witness_gap'] is not None:
            assert gcd(fib_pair(result['witness_gap'],n)[0],n)==d
    elif s=="PRIME":assert truth
    else:assert s in ("UNKNOWN_GAP_BUDGET","UNKNOWN_FAMILY_BUDGET")
    # Independent direct recurrence validates every claimed collision-free
    # prefix, including early termination and a partially filled final row.
    a,b=0,1
    prefix=result['examined_prefix']
    for k in range(1,prefix+1):
        a,b=b,(a+b)%n
        assert gcd(a,n)==1,(result,k)
    if 'common_rank' in result:
        L=result['common_rank']
        assert prefix==L-1 and fib_pair(L,n)[0]==0
    if result.get('method')=='exhaustive_no_closure':
        assert prefix==isqrt(n)+1

def main():
    rng=Random(20261208)
    truth=sieve(20000);counts=Counter()
    for n in range(2,20001):
        r=solve(n)
        check(r,truth[n]);assert r['status'] in ("PRIME","FACTOR")
        counts[(r['status'],r['method'])]+=1
    print("PASS exhaustive 2..20000:",dict(counts),flush=True)
    for i in range(2500):
        n=rng.randrange(2,20001);B=rng.randrange(1,30)
        r=solve(n,max_width=rng.randrange(1,8),max_gaps=B,max_family_checks=rng.randrange(0,4))
        check(r,truth[n])
    print("PASS 2500 randomized bounded/partial-row cases",flush=True)
    for n in (4181,5777,10877,13201,15251,64079,64681,67861,75077,97921):
        r=solve(n)
        assert r['status']=="FACTOR" and r["method"]=="common_family_divisor",r
    r=solve(4181,max_family_checks=0)
    assert r['status']=="UNKNOWN_FAMILY_BUDGET" and r['common_rank']==19
    print("PASS 10 same-family composites and explicit family budget stop",flush=True)
    primes=[p for p in range(2,1224) if truth[p]]
    assert len(primes)==200
    for p in primes:
        L=oracle_rank(p)
        x=exact_bounded_rank(p,p+1,max_width=64)
        assert x['status']=="RANK" and x['rank']==L
        sig=signature(p,L)
        f=sum((r*r-r-1)%p==0 for r in range(p))
        assert sig['fixed']==f and sig['orbits']*L+f-1==p
        a,b=1,0;M=0
        while True:
            a,b=b,(a+b)%p;M+=1
            if (a,b)==(1,0):break
        assert M==sig['full_period']
    print("PASS 200 exact prime profiles including full signed returns",flush=True)
    for _ in range(2500):
        n=rng.randrange(2,2**60);v=(rng.randrange(n),rng.randrange(n))
        w=shift(v,n)
        assert inverse_shift(w,n)==v
        assert overlap(v,w)%n==norm(v)%n
        assert norm(w)%n==-norm(v)%n
        assert norm(conjugate(v,n))%n==norm(v)%n
        j,k=sorted((rng.randrange(0,1000),rng.randrange(0,1000)))
        assert overlap(direction(j,n),direction(k,n))%n==(-1)**j*fib_pair(k-j,n)[0]%n
    print("PASS 2500 native scalar/overlap identities",flush=True)
    # Clock carriage: exact inherited 600-cell geometry and address bijection.
    C=clocks();assert len(C)==4 and all(len(c)==30 for c in C)
    assert len(set(sum((list(c) for c in C),[])))==len(vertices())==120
    for c in C:
        assert all(c[(t+15)%30]==qneg(c[t]) for t in range(30))
    for lap in range(3):
        got=set()
        for i in range(120*lap+1,120*(lap+1)+1):
            a=row_address(i);assert a['lap']==lap
            got.add(C[a['clock']][a['tick']])
        assert len(got)==120
    print("PASS 4 native H30 clocks, antipodes and 360 row addresses",flush=True)
    backends=["python"]
    try:
        validate_backend("gmp");backends.append("gmp")
    except RuntimeError:
        print("GMP optional backend unavailable; skipped")
    for n in (9,77,121,1009*1013,123456789123456789):
        for size in (3,17,65,257):
            a=[rng.randrange(n) for _ in range(size)]
            b=[rng.randrange(n) for _ in range(size+3)]
            c=[0]*(len(a)+len(b)-1)
            for i,x in enumerate(a):
                for j,y in enumerate(b):c[i+j]=(c[i+j]+x*y)%n
            pts=[rng.randrange(n) for _ in range(size)]
            expected=[]
            for x in pts:
                z=0
                for v in reversed(a):z=(z*x+v)%n
                expected.append(z)
            for backend in backends:
                assert mul(a,b,n,backend)==c
                assert list(evaluate(a,make_tree(pts,n,backend),n,backend))==expected
    for i in range(20):
        a=rng.randbytes(5000+80*i);b=rng.randbytes(4096+101*i)
        expected=packed_product(a,b,len(a)+len(b),"python")
        for backend in backends:assert packed_product(a,b,len(a)+len(b),backend)==expected
    for n in (9167401,2047219151,630459651863,78227162638253):
        if "gmp" in backends:
            a=solve(n,max_width=4096);b=solve(n,max_width=4096,backend="gmp")
            for r in (a,b):r.pop("seconds");r.pop("backend")
            assert a==b
    print("PASS polynomial ring arithmetic, packed backend and end-to-end differential checks:",backends,flush=True)

if __name__=="__main__":main()

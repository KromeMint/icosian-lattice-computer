from golden_fold import *
from carrier import vertices,dot4,add as qa,sub as qs
from random import Random
from time import perf_counter
rng=Random(20261208)
V=set(vertices())
gp=lambda q:tuple((b,a+b) for a,b in q)
gi=lambda q:tuple((b-a,a) for a,b in q)
qadd=lambda p,q:tuple(qa(a,b) for a,b in zip(p,q))
qsub=lambda p,q:tuple(qs(a,b) for a,b in zip(p,q))
edges=set()
count=0
for p in V:
    for q in V:
        u=qadd(p,gi(q));w=qadd(gi(p),q)
        assert qsub(gp(u),w)==p and qsub(gp(w),u)==q
        count+=1
        if dot4(p,q)==(2,-2):
            assert u in V and w in V and dot4(u,w)==(0,2)
            edges.add((u,w))
assert count==14400 and len(edges)==1440
print('PASS all 14400 ordered endpoint reconstructions; 1440 directed chords -> 1440 ordered edges',flush=True)
for N in (7,9,21,77,121,4181,5777,2**63-25):
    for _ in range(200):
        p=tuple(rng.randrange(N) for _ in range(2));q=tuple(rng.randrange(N) for _ in range(2))
        assert unfold_pair(*fold_pair(p,q,N),N)==(p,q)
        j,k=sorted((rng.randrange(0,100),rng.randrange(0,100)))
        g=(-1%N,-1%N)
        assert content(sub(powg(g,k,N),powg(g,j,N),N),N)==gcd(fib_pair(k-j,N)[0],N)
print('PASS 1600 modular fold inverses and golden overlap gcd equivalences',flush=True)
for N in (7,21,77,121,4181,5777,123456789123456789):
    g=(-1%N,-1%N);ig=(-2%N,1)
    for s in (1,2,3,7,16,31,53):
        P=ordered_product(s,g,N,'python')
        vals=geom_values(P,powg(g,s,N),powg(ig,s,N),s+3,N,'python')
        for i,got in enumerate(vals,1):
            x=powg(g,i*s,N);want=ONE
            for j in range(s):
                want=mul(want,sub(x,powg(g,j,N),N),N)
            assert got==want,(N,s,i,got,want)
print('PASS direct ordered polynomial and geometric evaluation comparisons',flush=True)
count=0
for N in range(2,3001):
    if N%5==0:continue
    count+=1
    B=isqrt(N)+1
    a,b=0,1
    exp=None
    for d in range(1,B+1):
        a,b=b,(a+b)%N
        h=gcd(a,N)
        if h>1:exp=(d,h);break
    r=first_nonunit(N,B)
    got=(r['gap'],r['gcd']) if 'gap' in r else None
    assert got==exp,(N,r,exp)
assert count==2399
print('PASS',count,'first-nonunit/coverage tests against direct recurrence (2..3000, excluding multiples of 5)',flush=True)

from packed_backend import validate_backend
try:
    validate_backend('gmp')
except RuntimeError:
    print('optional GMP unavailable')
else:
    for n in (2**63-25,123456789123456789):
        for size in (73,181,257):
            A=[(rng.randrange(n),rng.randrange(n)) for _ in range(size)]
            B=[(rng.randrange(n),rng.randrange(n)) for _ in range(size+3)]
            C=[ZERO]*(len(A)+len(B)-1)
            for i,x in enumerate(A):
                for j,y in enumerate(B):
                    C[i+j]=add(C[i+j],mul(x,y,n),n)
            assert poly(A,B,n,'python')==poly(A,B,n,'gmp')==C
    print('PASS six packed golden-convolution Python/GMP/direct comparisons',flush=True)

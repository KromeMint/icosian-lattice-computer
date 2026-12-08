"""Reference valuation/order test for fused scoring, selection, and extraction."""
from random import Random
from math import gcd
rng=Random(78465)
primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73]
selected=0
for case in range(250):
    A,B,C=[rng.randrange(-1000,1001) for _ in range(3)]
    if case%5==0:A*=37;B*=37;C*=37
    n=rng.randrange(32,1024);M=n//2;split=rng.randrange(3,len(primes));b=rng.randrange(3,8)
    size=1<<b;mask=size-1
    q=[(A*(j-M)+B)*(j-M)+C for j in range(n)]
    scores=[0]*n;ref=[sum(i+1 for i,p in enumerate(primes) if z%p==0) for z in q]
    buckets=[[] for _ in range((n+mask)>>b)]
    cuts=[rng.randrange(4,65) for _ in buckets]
    roots=[]
    for i,p in enumerate(primes):
        rr=[r for r in range(p) if ((A*(r-M)+B)*(r-M)+C)%p==0];roots.append(rr)
        for r in rr:
            for j in range(r,n,p):
                if i<split:scores[j]+=i+1
                else:buckets[j>>b].append((i<<b)|(j&mask))
    rem={};exps={}
    def extract(j,i):
        p=primes[i];assert rem[j]%p==0
        e=0
        while rem[j]%p==0:rem[j]//=p;e+=1
        exps[j][i]=e
    for k,events in enumerate(buckets):
        start=k*size
        for e in events:scores[start+(e&mask)]+=(e>>b)+1
        for j in range(start,min(start+size,n)):
            if scores[j]>=cuts[k] and q[j]:
                rem[j]=abs(q[j]);exps[j]={}
        # High factors extracted immediately, before the low-prime pass.
        for e in events:
            j=start+(e&mask);i=e>>b
            if j in rem:extract(j,i)
    assert scores==ref
    assert list(rem)==[j for j,z in enumerate(q) if z and ref[j]>=cuts[j>>b]]
    for i,p in enumerate(primes[:split]):
        for j in rem:
            if j%p in roots[i]:extract(j,i)
    for j in rem:
        z=abs(q[j]);ee={}
        for i,p in enumerate(primes):
            e=0
            while z%p==0:z//=p;e+=1
            if e:ee[i]=e
        assert (z,ee)==(rem[j],exps[j]);selected+=1
# New exact square congruence witnesses.
witnesses=[
(91141801394037795707729180007166492276087742672266179984451922493919393579807,
282018420312053348060662391622770767721,323176767294807918780492388808444042567,
48086011067641877926413369809722890155740448296484471079110895815084521895119,
14222563236612235032561550202295337572709866496478830257358871536929469885000),
(73737894218124835249869978660815957280974179593828910364433185877617770734811,
292190469558673084956396212828776779061,252362420750749207777837749987306060751,
25430254539554576806056982775619531642835034628417796988887673095865020783762,
47593334301041262675787330637237257456932899246905612284640955944417315752009),
(91141801394037795707729180007166492276087742672266179984451922493919393579807,
282018420312053348060662391622770767721,323176767294807918780492388808444042567,
84182946585216642145720139304120291217563870787868093085070773838835373104058,
5610380067757818978715474023524633514526423261673869802745030998074718239968)]
for N,p,q,x,y in witnesses:
    assert p*q==N and (x*x-y*y)%N==0 and gcd(x-y,N) in (p,q) and gcd(x+y,N) in (p,q)
print(f"PASS 250 fused score arrays, {selected} exact selections and valuation vectors, 3 nontrivial 256-bit witnesses")

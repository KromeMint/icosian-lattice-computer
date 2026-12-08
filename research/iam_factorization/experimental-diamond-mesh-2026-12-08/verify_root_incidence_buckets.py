"""Small independent exact integer tests of the co-index, and published witnesses."""
from random import Random
from math import gcd
rng=Random(8329821)
prime_list=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73]
checks=0
for case in range(250):
    A,B,C=[rng.randrange(-1000,1001) for _ in range(3)]
    if case%5==0:A*=37;B*=37;C*=37 # all-root prime incidence
    n=rng.randrange(32,1024);M=n//2;split=rng.randrange(3,len(prime_list));b=rng.randrange(3,8)
    mask=(1<<b)-1;bins=[[] for _ in range((n+mask)>>b)]
    Q=[(A*(j-M)+B)*(j-M)+C for j in range(n)]
    expected_score=[0]*n;score=[0]*n
    selected=[j for j in range(n) if Q[j] and rng.randrange(17)==0]
    rem={j:abs(Q[j]) for j in selected};exps={j:[] for j in selected}
    def divide(j,i):
        p=prime_list[i]
        assert rem[j]%p==0
        e=0
        while rem[j]%p==0:rem[j]//=p;e+=1
        exps[j].append((i,e))
    for i,p in enumerate(prime_list):
        weight=i+1
        for j in range(n):
            if Q[j]%p==0:expected_score[j]+=weight
        roots=[r for r in range(p) if ((A*(r-M)+B)*(r-M)+C)%p==0]
        for r in roots:
            for j in range(r,n,p):
                score[j]+=weight
                if i>=split:bins[j>>b].append((i<<b)|(j&mask))
                elif j in rem:divide(j,i)
    for k in sorted({j>>b for j in selected}):
        for e in bins[k]:
            j=(k<<b)+(e&mask);i=e>>b
            if j in rem:divide(j,i)
    assert score==expected_score
    for j in selected:
        q=abs(Q[j]);ee=[]
        for i,p in enumerate(prime_list):
            e=0
            while q%p==0:q//=p;e+=1
            if e:ee.append((i,e))
        assert (rem[j],exps[j])==(q,ee);checks+=1
witnesses=[
(91141801394037795707729180007166492276087742672266179984451922493919393579807,
 282018420312053348060662391622770767721,323176767294807918780492388808444042567,
 28166348112147813687809039040213469827701029598747670467896085235828828247881,
 39422774882507620821574014838201595608632163237783743433569330990262761746217),
(73737894218124835249869978660815957280974179593828910364433185877617770734811,
 292190469558673084956396212828776779061,252362420750749207777837749987306060751,
 56117447686504872793545256198584877647490805771523302947040722945435758234693,
 17152534279205173048741893031186439369412935659507308861890825510922989631503)]
for N,p,q,x,y in witnesses:
    assert N==p*q and (x*x-y*y)%N==0 and gcd(x-y,N) in (p,q) and gcd(x+y,N) in (p,q)
print(f"PASS 250 random polynomial score arrays, {checks} exact candidate valuation vectors, {len(witnesses)} exact 256-bit witnesses")

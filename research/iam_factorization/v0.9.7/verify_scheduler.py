"""Independent direct oracle for small tests only; solver has no oracle."""
import random,math
from scheduler import *
from golden import fib_pair
rng=random.Random(9701)
assert verify_catalogue()
def direct(N,q,e):
    if q.name=='golden':return math.gcd(fib_pair(e,N)[0],N)
    a,b=1,0
    for bit in bin(e)[2:]:
        a,b=(a*a-q.D*b*b)%N,2*a*b%N
        if bit=='1':a,b=(q.s*a-q.D*b)%N,(a+q.s*b)%N
    return math.gcd(b,N)
# For every nondegenerate prime/composite tested, compare the exact
# class relationships rather than simply check numerical rotor traces.
ct=0
for N in range(3,1500,2):
    for s,D,k,s2 in [(1,2,1,2),(1,7,2,3),(1,11,2,5)]:
        if math.gcd(2*D*(s*s+D)*(s2*s2+D),N)>1:continue
        q=Query(N,('p',s,D,k));r=Query(N,('c',s2,D,1))
        for m in (2,12,30,120):
            for j in (1,2,3,9,17):
                assert direct(N,q,m*k*j)==direct(N,r,m*j);ct+=1
print('PASS',ct,'exact class-transport gcd comparisons')
# Compare every recorded first closure and transported prefix to direct recurrence.
# At retirement, independently brute force the exact common exponent (small N).
checks=aliases=retired=0
for _ in range(700):
    N=rng.randrange(3,12000)|1;W=rng.choice([2,4,8,16,32,64,128]);B=rng.randrange(1,140)
    r=solve(N,lift_width=W,fold_width=rng.randrange(1,20),max_gaps=B,backend='python')
    Q={z[0]:Query(N,z) for z in SPECS}
    if r['status']=='FACTOR':assert r['factor']*r['cofactor']==N and 1<r['factor']<N
    if r.get('method') in ('closure','strip'):
        q=Q[r['arm']];M=math.lcm(*range(1,r['W']+1))
        assert direct(N,q,int(r['witness_hex'],16) if r['method']=='strip' else M*q.extra*r['gap'])==r['factor']
    for a in r['ledger']:
        if a['action']=='lift':
            M=math.lcm(*range(1,a['W']+1))
            for z in a['arms']:
                q=Q[z['arm']]
                assert direct(N,q,M*q.extra)==z['gcd']
                assert all(direct(N,q,M*q.extra*j)==1 for j in range(1,z['transported']+1))
                checks+=1
        if a['action']=='fold':
            q=Q[a['arm']];M=math.lcm(*range(1,a['W']+1))
            want=next(((j,d) for j in range(1,a['cap']+1) if (d:=direct(N,q,M*q.extra*j))>1),None)
            assert want==( (a['gap'],a['gcd']) if 'gap'in a else None)
            checks+=1
        if a['action']=='strip':
            aliases+=1;q=Q[a['arm']]
            if 'common_rank_hex'in a:
                E=int(a['common_rank_hex'],16)
                assert direct(N,q,E)==N
                # E must be the same first rank for every p|N: hence no proper gcd ever.
                # Trial division here is strictly a test oracle.
                import sympy as sp
                for p in sp.factorint(N):
                    qp=Query(int(p),next(z for z in SPECS if z[0]==q.name))
                    assert direct(int(p),qp,E)==p
                    assert all(direct(int(p),qp,E//int(l))==1 for l in sp.factorint(E))
                retired+=1
print('PASS',checks,'ledger/first collision checks;',aliases,'aliases;',retired,'certified retirements')
# Direct cap test, treated as work proxy (not equality of CPU seconds).
r=solve(142324516782247,work_cap=1)
assert r['fold_work']<=1 and r['status']=='UNKNOWN'
print('PASS work-cap guard')

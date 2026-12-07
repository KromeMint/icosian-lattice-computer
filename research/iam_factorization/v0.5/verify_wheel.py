from itertools import product
from math import gcd
from random import Random
from paired_wheel import solve,lift
import carrier as C

def ref(N,k):
    lo,hi=1<<(k-1),(1<<k)-1
    return sorted((p,N//p) for p in range(lo,hi+1) if N%p==0 and p<=N//p<=hi)

def run():
    checked=0
    for k in range(3,6):
        lo,hi=1<<(k-1),(1<<k)-1
        for N in range(lo*lo|1,hi*hi+1,2):
            if gcd(N,30)!=1:continue
            want=ref(N,k)
            a=solve(N,k,wheel=False,exchange=False,hull=True)
            b=solve(N,k,wheel=True,exchange=True,hull=True)
            c=solve(N,k,wheel=True,exchange=True,hull=False)
            assert all(x['status']=='EXACT' for x in (a,b,c))
            assert sorted(set(tuple(sorted(p)) for p in a['factors']))==want
            assert b['factors']==c['factors']==want,(N,k,b,c,want)
            checked+=1
    r=Random(743)
    for _ in range(500):
        k=r.randrange(6,10);lo,hi=1<<(k-1),(1<<k)-1
        N=r.randrange(lo*lo,hi*hi+1)|1
        if gcd(N,30)!=1:continue
        a=solve(N,k)
        assert a['status']=='EXACT' and a['factors']==ref(N,k)
        checked+=1
    clocks=C.clocks();assert len(clocks)==4 and len(set(sum(clocks,())))==120
    for orb in clocks:
        for k,z in enumerate(orb):
            assert C.tick(z)==orb[(k+1)%30]
            assert C.qneg(z)==orb[(k+15)%30]
    for parity in (0,1):
        # Bit 1 certifies allowed branch. 00,01,10,11 correspond to
        # the four clock slots; 1 means fifteen-tick phase flip.
        table=tuple(int(t^u==parity) for t,u in product((0,1),repeat=2))
        assert C.truth_bits(C.truth_vertex(table))==table
        for t,u in product((0,1),repeat=2):
            assert C.gate_word(table,t,u)==C.power(C.ALPHA,table[2*t+u])
        assert sum(table)==2
    for _ in range(10000):
        m=r.choice((2,30,60,120,240,960));a=r.randrange(1,m,2);b=r.randrange(1,m,2);d=r.randrange(-10000,10001)
        N=a*b+m*d
        for t in (0,1):
            p,q,e,u=lift(a,b,m,d,t)
            assert p*q+2*m*e==N and t^u==d%2
            # division by two requires a doubled phase modulus (60)
            B=t*b+u*a+t*u*m
            assert ((d-B)%60)//2==e%30
            assert clocks[2*t+u][e%30] in C.vertices()
    print(f'PASS {checked} exact factor-set controls; 20,000 signed-gap lifts; 120 clock ticks and antipodes; 8 native mask entries')
if __name__=='__main__':run()

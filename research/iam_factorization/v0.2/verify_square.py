from signed_square import search,allowed_phases
from verify_wheel import ref
from math import gcd
from random import Random
import carrier as C
def run():
    checked=0;r=Random(408)
    for k in range(3,9):
        lo,hi=1<<(k-1),(1<<k)-1
        for _ in range(200):
            N=r.randrange(lo*lo,hi*hi+1)|1
            for m in (1,30,120,1920):
                x=search(N,k,m,trace=True)
                assert x['status']=='EXACT' and x['factors']==ref(N,k),(k,N,m,x)
            y=search(N,k,120,projected=True)
            assert y['status']=='EXACT' and y['factors']==ref(N,k)
            checked+=1
    cs=C.clocks()
    for r in range(120):
        c,t=divmod(r,30)
        if t!=29:assert C.tick(cs[c][t])==cs[c][t+1]
    for N in range(1,120,2):
        R=set(allowed_phases(N,120))
        assert R=={u for u in range(120) if any((u*u-v*v-N)%120==0 for v in range(120))}
    print('PASS',checked,'factor-set controls x four phase moduli plus paired projection; all 60 odd residues modulo 120; within-clock phase steps')
if __name__=='__main__':run()

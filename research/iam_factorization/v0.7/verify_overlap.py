import json
from fractions import Fraction
from random import Random
from math import gcd,isqrt
from signed_overlap import gaps,residual_support,native_pair,phase_cosets
from pathlib import Path
def main():
    rng=Random(1202407);ninputs=0;ncells=0;nsupport=0;eliminated=0;children=0
    for k in (3,4,5,6,8,10,12):
        L,H=1<<(k-1),(1<<k)-1
        for i in range(40):
            N=(rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1) if i%2 else rng.randrange(L*L,H*H+1)|1
            expected={(p,N//p) for p in range(L,min(H,isqrt(N))+1) if N%p==0 and N//p<=H}
            found=set()
            for g in gaps(N,k,9,halves=True):
                ncells+=1;S,raw,_=residual_support(N,g,120,k)
                if not S:eliminated+=1
                nsupport+=len(S)
                for p,q in expected:
                    if not g.left<=Fraction(q,p)<=g.right:continue
                    u,v=g.forward(p,q)
                    assert g.inverse(u,v)==(p,q) and gcd(u,v)==gcd(p,q) and g.norm(u,v)==N
                    assert g.ulo<=u<=g.uhi and g.vlo<=v<=g.vhi
                    assert (u%120,v%120) in S
                    for M in (7,11,15,24):
                        ss,_,_=residual_support(N,g,M,k);assert (u%M,v%M) in ss
                    side,(s,t)=g.children(u,v)
                    assert min(s,t)>=0
                    if side=='left':assert ((g.b+g.d)*q-(g.a+g.c)*p)==u-v and g.c*p-g.d*q==v
                    else:assert (g.b+g.d)*q-(g.a+g.c)*p==u-v
                    # Verify exact inverse of the two child coordinates.
                    if side=='left':
                        assert ((g.b+g.d)*s+g.b*t,(g.a+g.c)*s+g.a*t)==(p,q)
                    else:
                        assert (g.d*s+(g.b+g.d)*t,g.c*s+(g.a+g.c)*t)==(p,q)
                    children+=1
                if not S:continue
                for u in range(g.ulo,g.uhi+1):
                    # Exhaust the small lattice via inverse monotonic norm.
                    lo,hi=g.vlo,g.vhi
                    while lo<=hi:
                        v=(lo+hi)//2;D=g.norm(u,v)
                        if D<N:lo=v+1
                        elif D>N:hi=v-1
                        else:
                            p,q=g.inverse(u,v)
                            if L<=p<=q<=H and g.left<=Fraction(q,p)<=g.right:
                                assert (u%120,v%120) in S;found.add((p,q))
                            break
            assert found==expected,(N,k,found,expected)
            ninputs+=1
    C,H=phase_cosets()
    assert sorted(H.count(i) for i in range(5))==[24]*5
    for a in range(120):
        for b in range(120):native_pair(a,b)
    print('PASS',ninputs,'exhaustive factor-set comparisons;',ncells,'half-cells;',eliminated,'empty phase-support certificates;',children,'child inversions;',14400,'H24 overlap checks')
if __name__=='__main__':main()

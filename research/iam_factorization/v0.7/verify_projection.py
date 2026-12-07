from math import gcd,isqrt
from random import Random
from fractions import Fraction
from pathlib import Path
from paired_projection import projection,pairs,lanes_for,masks
from ratio_atlas import atlas,Cell
from weighted_scan import scan
from weighted_factor import certificate
from signed_square import allowed_phases
import json

def main():
    rng=Random(20261207);nchecks=0;ncells=0
    # Compare exact projected residue sets against explicit p,q enumeration,
    # including N sharing a prime with the modulus.
    for M in (3,5,7,11,12,15,16,24):
        for m,n in ((1,1),(2,1),(3,2),(5,3),(7,5),(7,4),(11,3)):
            s=2 if m%2 and n%2 else 1;H=s*M
            for N in range(1,H,2):
                ref={((m*p+n*q)//s)%M for p in range(H) for q in range(H)
                     if (p*q-N)%H==0 and (H%2 or (p%2 and q%2)) and (m*p+n*q)%s==0}
                got=projection(N,m,n,s,M,12)
                assert got==ref
                assert got<=set(allowed_phases(4*m*n*N//s**2,M))
                nchecks+=1
    # Prime field: if N,m,n are units then square-mask equivalence;
    # if N is a unit and exactly one weight vanishes, x must be a unit.
    eq=0
    for l in (3,5,7,11,13,17,19):
        for m,n in ((1,1),(l,1),(l+1,1),(2,l),(2,1)):
            s=2 if m%2 and n%2 else 1
            for N in range(1,l):
                N=N if N%2 else N+l
                got=projection(N,m,n,s,l,16)
                ref=set(allowed_phases(4*m*n*N//s**2,l)) if m*n%l else set(range(1,l))
                assert got==ref;eq+=1
    # Full small-input atlas enumeration including composite factors.
    count=0;total=0
    for k in (3,4,5,6,8,10,12):
        lo,hi=1<<(k-1),(1<<k)-1
        for i in range(60):
            N=rng.randrange(lo*lo,hi*hi+1)|1 if i%2 else (rng.randrange(lo,hi+1)|1)*(rng.randrange(lo,hi+1)|1)
            expected={(p,N//p) for p in range(lo,min(hi,isqrt(N))+1) if N%p==0 and N//p<=hi}
            found=set()
            for c in atlas(N,k,7):
                if not c.span:continue
                ls=lanes_for(N,k,c,12,False)
                R=scan(c.radicand,c.lo,c.hi,ls,lambda x,y:certificate(N,k,c,x,y),
                       e=12,primes=(7,11,13,17),prime_masks=masks(N,k,c,(7,11,13,17),False),
                       fold=2,fold_min=2)
                assert R['status']=='EXACT'
                found.update(R['factors']);total+=1
            assert found==expected
            count+=1
    # True weighted cells are retained for every certified rough pair:
    # test all eligible scales including both orientations and true lane.
    for a in json.loads(Path('rough_inputs.json').read_text()):
        p,q,N,k=[a[z] for z in ('p','q','N','k')]
        for Q in (7,15,31,63,127):
            covered=0
            for c in atlas(N,k,Q):
                if not c.ratio_lo<=Fraction(q,p)<=c.ratio_hi:continue
                x=(c.m*p+c.n*q)//c.scale;y=abs(c.m*p-c.n*q)//c.scale
                assert c.lo<=x<=c.hi and (p,q) in certificate(N,k,c,x,y)
                for promise in (False,True):
                    assert any(x%l.period==l.residue for l in lanes_for(N,k,c,64,promise))
                    assert all(x%l in S for l,S in masks(N,k,c,(7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103),promise))
                covered+=1;ncells+=1
            assert covered
    print('PASS',nchecks,'explicit modular pair comparisons;',eq,'prime field equivalences;',count,'exhaustive factor-set controls;',total,'cell scans;',ncells,'rough true-cell preservation tests')
if __name__=='__main__':main()

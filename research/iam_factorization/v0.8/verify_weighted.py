"""Independent exact checks for ratio atlas, both parity branches,
weighted certificate and complete factor sets."""
from fractions import Fraction
from math import gcd,isqrt
from random import Random
from ratio_atlas import farey,mediant_centers,atlas,ratio_bounds,ceil_sqrt,floor_sqrt
from weighted_factor import search,lanes_for,certificate,plan
from compressed_phase import square2
from signed_square import allowed_phases
from weighted_scan import scan

def run():
    rng=Random(530120)
    farey_controls=0;coverage=0;parity=0;sets=0;scan_tests=0
    for Q in range(1,81):
        fs=farey(Q)
        assert mediant_centers(Q)==fs
        want=sorted({Fraction(m,n) for n in range(1,Q+1) for m in range(n,2*n+1)})
        assert [Fraction(m,n) for m,n in fs]==want
        assert all(gcd(m,n)==1 for m,n in fs)
        assert all(c*b-a*d==1 and b+d>Q for (a,b),(c,d) in zip(fs,fs[1:]))
        farey_controls+=1
    # Alternating mediants give consecutive Fibonacci convergents.
    a,b,c,d=1,1,2,1;F=[0,1]
    for _ in range(30):F.append(F[-1]+F[-2])
    for j in range(3,27):
        m,n=a+c,b+d
        assert (m,n)==(F[j+1],F[j])
        # First 3/2 is below phi, then 5/3 is above, and so on.
        if j%2:a,b=m,n
        else:c,d=m,n
    for _ in range(500):
        k=rng.randrange(2,24);L,H=1<<(k-1),(1<<k)-1
        p,q=sorted((rng.randrange(L,H+1)|1,rng.randrange(L,H+1)|1));N=p*q
        Q=rng.randrange(1,40);t=Fraction(q,p);R=ratio_bounds(N,k)
        assert R[0]<=t<=R[1]
        cs=atlas(N,k,Q);matches=[c for c in cs if c.ratio_lo<=t<=c.ratio_hi]
        assert matches
        for c in cs:
            assert c.ratio_lo<=c.ratio_hi
            assert max(abs(c.m-c.n*c.ratio_lo),abs(c.m-c.n*c.ratio_hi))<=Fraction(1,Q+1)
            if c.span:
                # Exact endpoint bound, with the support-count theorem:
                # at most 1+sqrt(N)/(4*n*(Q+1)^2) integers.
                if c.span>1:
                    assert (4*c.n*(Q+1)**2*(c.span-1))**2<=N
        for c in matches:
            x=(c.m*p+c.n*q)//c.scale;y=abs(c.m*p-c.n*q)//c.scale
            assert c.lo<=x<=c.hi and x*x-y*y==c.radicand
            assert (p,q) in certificate(N,k,c,x,y)
            ls=lanes_for(c,64)
            assert sum(x%l.period==l.residue for l in ls)==1
            coverage+=1
        # Nonperfect ratio endpoints floor/ceil inequalities.
        z=Fraction(rng.randrange(1,1<<80),rng.randrange(1,1<<20))
        a,b=floor_sqrt(z),ceil_sqrt(z)
        assert a*a<=z<(a+1)**2 and (b-1)**2<z<=b*b
    for k in range(2,12):
        L,H=1<<(k-1),(1<<k)-1
        Ns={rng.randrange(L*L,H*H+1)|1 for _ in range(12)}
        Ns.update((rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1) for _ in range(14))
        for N in Ns:
            want=[(p,N//p) for p in range(L,H+1) if N%p==0 and p<=N//p<=H]
            for Q in (1,3,7):
                r=search(N,k,Q,primes=(7,11,13),first=False,window=53,chunk=37,fold=2,fold_min=1)
                assert r['status']=='EXACT' and r['factors']==want,(N,k,Q,r,want)
                sets+=1
            for c in atlas(N,k,3):
                if c.scale!=1:continue
                ls=lanes_for(c,12);qr=set(allowed_phases(c.radicand,15))
                for x in range(120):
                    expect=(x%2==1 and square2(x*x-c.radicand,13) and x%15 in qr)
                    assert sum(x%l.period==l.residue for l in ls)==expect
                    parity+=1
    for _ in range(100):
        k=rng.randrange(6,12);L,H=1<<(k-1),(1<<k)-1
        N=(rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1)
        cs=[c for c in atlas(N,k,5) if c.span]
        if not cs:continue
        c=rng.choice(cs);ls=lanes_for(c,12);ps=(7,11,13,17)
        w=[];count=0
        for x in range(c.lo,c.hi+1):
            if not any(x%l.period==l.residue for l in ls):continue
            if not all(x%p in allowed_phases(c.radicand,p) for p in ps):continue
            count+=1;D=x*x-c.radicand;y=isqrt(D)
            if y*y==D:w.extend(certificate(N,k,c,x,y))
        r=scan(c.radicand,c.lo,c.hi,ls,lambda x,y:certificate(N,k,c,x,y),
               primes=ps,first=False,chunk=37,window=31,fold=3,fold_min=1)
        assert r['status']=='EXACT' and r['checks']==count and r['factors']==sorted(set(w))
        scan_tests+=1
    N=157517198518781*246431069772761
    assert search(N,48,Q=7,max_cells=0)['status']=='UNKNOWN_CELL_BUDGET'
    assert search(N,48,Q=7,max_total_span=0)['status']=='UNKNOWN_SPAN_BUDGET'
    assert search(N,48,Q=7,index_cap=0)['status']=='UNKNOWN_INDEX_BUDGET'
    print('PASS',farey_controls,'complete rational atlas controls;',coverage,'weighted coverage certificates;',
          parity,'mixed-parity residues;',sets,'complete factor sets;',scan_tests,'matched weighted scans; budget controls')
if __name__=='__main__':run()

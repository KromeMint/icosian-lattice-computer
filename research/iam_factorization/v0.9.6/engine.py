"""Native geometric plane arms, width envelope then exact folded scans."""
from math import gcd
from time import perf_counter
from hashlib import sha256
from geometry import arms
from plane_fold import Plane,first_nonunit
from envelope import events_through,product

def solve(N,*,lift_width=2**18,fold_width=2**18,max_gaps=2**36,backend='gmp',max_arms=0):
    if N<2 or min(lift_width,fold_width,max_gaps)<1:raise ValueError('bad budget')
    start=perf_counter();log=[]
    def out(status,**kw):return dict(version='0.9.6-planes',N=N,status=status,lift_width=lift_width,fold_width=fold_width,
                                    gap_budget=max_gaps,arms=log,seconds=perf_counter()-start,**kw)
    def factor(d,**kw):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**kw)
    if N%2==0 and N>2:return factor(2,method='base')
    if N==2:return out('UNKNOWN_PRIME_INPUT')
    events=events_through(lift_width);multipliers=[p for _,p in events]
    A=arms();A=A[:max_arms] if max_arms else A
    active=[]
    # Probe every geometric arm cheaply before any expensive convolution.
    for s,D in A:
        begin=perf_counter();R=Plane(N,D);alpha=(s%N,1)
        d=gcd(2*D*(s*s+D),N)
        row=dict(s=s,D=D,base_gcd=d);log.append(row)
        if 1<d<N:return factor(d,method='plane_singular_norm',plane=[s,D])
        if d==N:row['status']='DEGENERATE';continue
        U=alpha
        for q in multipliers:U=R.pow(U,q)
        d=gcd(U[1],N);row.update(seed_gcd=d,seed_s=perf_counter()-begin)
        if 1<d<N:return factor(d,method='plane_seed',plane=[s,D],lifted_gap=1)
        if d==N:
            row['status']='FULL_SEED_ALIAS' # no false prime/factor; bracket below
            active.append((R,alpha,U,row,1,d));continue
        active.append((R,alpha,U,row,None,None))
    # Use deterministic ordered arm scheduling, cap each independently.
    for R,alpha,U,row,j,d in active:
        if j is None:
            r=first_nonunit(R,U,max_gaps,fold_width,backend,prefix=1)
            row.update(fold=r,status=r['status'])
            if r['status']=='NO_COLLISION':continue
            j=r['gap'];d=r['gcd']
        assert gcd(R.pow(U,j)[1],N)==d
        if d<N:return factor(d,method='plane_fold',plane=[row['s'],row['D']],lifted_gap=j)
        # Full alias is valid but this experimental driver does not claim prime.
        # Try exact stripping of moderate event products? For large seed
        # exponents, use further independent geometry arms instead.
        row['status']='FULL_ALIAS_UNRESOLVED'
    return out('UNKNOWN_GEOMETRY_BUDGET')

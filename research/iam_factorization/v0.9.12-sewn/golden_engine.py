"""IAM v0.9: first-nonunit golden closure, family resolution, exact budgets."""
from math import gcd,isqrt
from time import perf_counter
from golden import (fib_pair, shift, normalize, power_params, apply_power,
                    family_candidates, lower_bound)
from polyfold import make_tree,evaluate
from packed_backend import validate_backend

VERSION="0.9.0"

def row_address(i):
    """Four H30 lanes, interleaved by tick, repeating in 120-row laps.
    A logical address, not a claim of hardware acceleration.
    """
    if i<1:raise ValueError("row >= 1")
    lap,slot=divmod(i-1,120)
    tick,clock=divmod(slot,4)
    return dict(lap=lap,clock=clock,tick=tick)

def solve(n,*,max_width=4096,max_gaps=None,max_family_checks=100000,backend="python"):
    """Only N and explicit resource caps enter this engine.
    max_width caps baby length and giant-row count; max_gaps optionally
    further caps the covered prefix. Last row is padded for evaluation.
    A proper coordinate gcd from a padded row is still a valid factor.
    """
    if n<2 or max_width<1 or max_family_checks<0 or (max_gaps is not None and max_gaps<1):
        raise ValueError("invalid integer or budget")
    validate_backend(backend)
    started=perf_counter()
    full=isqrt(n)+1
    B=min(full,max_width**2, max_gaps if max_gaps is not None else full)
    s=isqrt(B-1)+1
    rows=(B+s-1)//s
    stats=dict(version=VERSION,N=n,backend=backend,full_gap_bound=full,gap_budget=B,
               width=s,planned_rows=rows,examined_prefix=0,
               baby_evaluations=0,giant_evaluations=0,polynomial_rows=0,
               individual_overlaps=0,family_checks=0)
    def done(status,**payload):
        return dict(stats,status=status,**payload,seconds=perf_counter()-started)
    def factor(d,method,gap=None,**payload):
        assert 1<d<n and n%d==0
        if gap is not None:assert gcd(fib_pair(gap,n)[0],n)==d
        return done("FACTOR",factor=d,cofactor=n//d,method=method,
                    witness_gap=gap,**payload)
    def family(L,**payload):
        # Every earlier gap has gcd 1; a full first collision gives the
        # exact rank of every prime divisor without factoring L.
        assert stats["examined_prefix"]==L-1 and fib_pair(L,n)[0]==0
        lower=lower_bound(L)
        info=dict(common_rank=L,lower_prime_bound=lower,**payload)
        if lower*lower>n:
            return done("PRIME",method="common_family_bound",**info)
        for d in family_candidates(n,L):
            if stats["family_checks"]>=max_family_checks:
                return done("UNKNOWN_FAMILY_BUDGET",method="common_family",**info)
            stats["family_checks"]+=1
            if n%d==0:return factor(d,"common_family_divisor",**info)
        return done("PRIME",method="common_family_exhausted",**info)
    if n in (2,5):return done("PRIME",method="base_prime")
    for d in (2,5):
        if n%d==0:return factor(d,"base_division")

    # Prefix 1..s-1 is tested directly while constructing baby directions.
    # This also prevents duplicate projective states among the babies.
    babies=[];v=(1,0)
    for j in range(s):
        r,w=normalize(v,n,j)
        stats["baby_evaluations"]+=1
        if w:return factor(w[0],"baby_coefficient",w[1],baby_index=j)
        if j and v[1]==0:
            return family(j,baby_index=j)
        if j:stats["examined_prefix"]=j
        babies.append(r)
        v=shift(v,n)

    # Construct each giant from the previous by one exact golden jump.
    params=power_params(s,n);v=(1,0)
    giants=[]
    for i in range(1,rows+1):
        v=apply_power(v,params,n)
        r,w=normalize(v,n,i*s)
        stats["giant_evaluations"]+=1
        if w:return factor(w[0],"giant_coefficient",w[1],row=i,
                            carrier_address=row_address(i))
        giants.append(r)

    affine_babies=[r for r in babies if r is not None]
    affine_giants=[r for r in giants if r is not None]
    # baby index 0 is affine, so P is never empty.
    P=make_tree(affine_babies,n,backend)[0]
    values=iter(evaluate(P,make_tree(affine_giants,n,backend),n,backend)) if affine_giants else iter(())
    has_infinity=None in babies
    for i,x in enumerate(giants,1):
        start=(i-1)*s+1;end=min(i*s,B)
        if end<=stats["examined_prefix"]:
            if x is not None:next(values)
            continue
        if x is None:
            maybe=has_infinity
        else:
            value=next(values)
            stats["polynomial_rows"]+=1
            maybe=gcd(value,n)!=1
        if maybe:
            # Inspect in increasing gap order. A product gcd of N may
            # combine distinct witnesses, not necessarily a full collision.
            for d in range(max(start,stats["examined_prefix"]+1),end+1):
                j=i*s-d
                r=babies[j]
                stats["individual_overlaps"]+=1
                if x is None or r is None:
                    g=n if x is None and r is None else 1
                else:
                    g=gcd(x-r,n)
                if g==n:
                    return family(d,row=i,baby_index=j,carrier_address=row_address(i))
                if g>1:
                    return factor(g,"partial_overlap",d,row=i,baby_index=j,
                                  carrier_address=row_address(i))
                stats["examined_prefix"]=d
        else:
            stats["examined_prefix"]=end
    assert stats["examined_prefix"]==B
    if B==full:
        return done("PRIME",method="exhaustive_no_closure")
    return done("UNKNOWN_GAP_BUDGET",method="no_collision_in_covered_prefix")

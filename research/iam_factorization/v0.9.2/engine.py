"""v0.9.2 experimental successor. Exact ordered golden fold core."""
from math import isqrt,gcd
from time import perf_counter
from window_fold import first_nonunit
from golden import family_candidates,lower_bound,fib_pair

def row_address(i):
    lap,slot=divmod(i-1,120)
    tick,clock=divmod(slot,4)
    return dict(lap=lap,clock=clock,tick=tick)

def solve(n,*,max_width=4096,max_gaps=None,max_family_checks=100000,backend="python",tile_rows=None):
    if n<2 or max_width<1 or max_family_checks<0 or (max_gaps is not None and max_gaps<1):
        raise ValueError("invalid integer or budget")
    start=perf_counter()
    H=isqrt(n)+1
    B=min(H,max_width**2 if max_gaps is None else max_gaps)
    out=dict(version="0.9.2",N=n,full_gap_bound=H,gap_budget=B,backend=backend,
             examined_prefix=0,family_checks=0)
    def done(status,method,**kw):
        return dict(out,status=status,method=method,**kw,seconds=perf_counter()-start)
    def factor(d,method,**kw):
        assert 1<d<n and n%d==0
        return done("FACTOR",method,factor=d,cofactor=n//d,**kw)
    if n in (2,5):return done("PRIME","base_prime")
    for p in (2,5):
        if n%p==0:return factor(p,"base_division")
    r=first_nonunit(n,B,backend,max_width,tile_rows)
    out.update(examined_prefix=r["prefix"],width=r["width"],planned_rows=r["rows"],
               fold_build_s=r["build_s"],fold_eval_s=r["eval_s"],tile_rows=r["tile_rows"],tiles=r["tiles"])
    if r["status"]=="NO_COLLISION":
        return done("PRIME","exhaustive_no_closure") if B==H else done("UNKNOWN_GAP_BUDGET","no_collision_in_covered_prefix")
    L=r["gap"];d=r["gcd"]
    assert gcd(fib_pair(L,n)[0],n)==d
    i=(L+r["width"]-1)//r["width"]
    out.update(row=i,baby_index=i*r["width"]-L,carrier_address=row_address(i))
    if d<n:return factor(d,"partial_overlap",witness_gap=L)
    lower=lower_bound(L)
    out.update(common_rank=L,lower_prime_bound=lower)
    if lower*lower>n:return done("PRIME","common_family_bound")
    for p in family_candidates(n,L):
        if out["family_checks"]>=max_family_checks:return done("UNKNOWN_FAMILY_BUDGET","common_family")
        out["family_checks"]+=1
        if n%p==0:return factor(p,"common_family_divisor")
    return done("PRIME","common_family_exhausted")

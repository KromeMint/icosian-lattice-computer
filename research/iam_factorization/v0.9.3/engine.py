"""v0.9.3: lift the ordered golden walk by a fixed public atlas scale."""
from math import isqrt,gcd
from time import perf_counter
from golden import fib_pair,lower_bound,family_candidates
from window_fold import first_nonunit
from lift_atlas import scale,strip_full

def solve(n,*,lift='clock30',max_width=4096,max_gaps=None,tile_rows=None,max_family_checks=100000,backend='python'):
    if n<2 or max_width<1 or max_family_checks<0 or (max_gaps is not None and max_gaps<1) or (tile_rows is not None and tile_rows<1):
        raise ValueError('invalid input or budget')
    start=perf_counter();m,fs=scale(lift)
    H=(isqrt(n)+1)//gcd(m,2)
    B=min(H,max_width**2 if max_gaps is None else max_gaps)
    out=dict(version='0.9.3',N=n,lift=lift,m=m,full_lifted_bound=H,lifted_gap_budget=B,
             examined_lifted_prefix=0,family_checks=0,backend=backend)
    def done(status,method,**kw):return dict(out,status=status,method=method,**kw,seconds=perf_counter()-start)
    def factor(d,method,**kw):
        assert 1<d<n and n%d==0
        if 'witness_gap' in kw:assert gcd(fib_pair(kw['witness_gap'],n)[0],n)==d
        return done('FACTOR',method,factor=d,cofactor=n//d,**kw)
    if n in (2,5):return done('PRIME','base_prime')
    for p in (2,5):
        if n%p==0:return factor(p,'base_division')
    r=first_nonunit(n,B,backend,max_width,tile_rows,m=m)
    out.update(examined_lifted_prefix=r['prefix'],width=r['width'],planned_rows=r['rows'],
               tile_rows=r['tile_rows'],tiles=r['tiles'],fold_build_s=r['build_s'],fold_eval_s=r['eval_s'])
    if r['status']=='NO_COLLISION':
        return done('PRIME','exhaustive_lifted_no_closure') if B==H else done('UNKNOWN_GAP_BUDGET','no_lifted_collision')
    j=r['gap'];d=r['gcd'];out.update(lifted_gap=j,original_overlap_index=m*j)
    assert gcd(fib_pair(m*j,n)[0],n)==d
    if d<n:return factor(d,'partial_lifted_overlap',witness_gap=m*j)
    z=strip_full(n,j,m,fs)
    if 'factor' in z:return factor(z['factor'],'strip_full_lift',witness_gap=z['witness_gap'])
    L=z['common_rank'];assert L>=3
    lo=lower_bound(L);out.update(common_rank=L,lower_prime_bound=lo)
    if lo*lo>n:return done('PRIME','common_family_bound')
    for p in family_candidates(n,L):
        if out['family_checks']>=max_family_checks:return done('UNKNOWN_FAMILY_BUDGET','common_family')
        out['family_checks']+=1
        if n%p==0:return factor(p,'common_family_divisor')
    return done('PRIME','common_family_exhausted')

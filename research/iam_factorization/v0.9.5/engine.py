"""Cyclic period envelope: cheap width lifts, terminal folded scan."""
from math import gcd,isqrt
from time import perf_counter
from golden import fib_pair,lower_bound,family_candidates
from envelope import Envelope,digest,strip_blocks
from recursive_lift import plan
from window_fold import first_nonunit

def solve(n,*,max_width=4096,max_gaps=None,tile_rows=None,max_family_checks=100000,backend='python',cycles_cap=6,base_atlas=200):
    if n<2 or min(max_width,cycles_cap)<1 or max_family_checks<0 or (max_gaps is not None and max_gaps<1) or (tile_rows is not None and tile_rows<1):
        raise ValueError('bad budget')
    start=perf_counter();H=(isqrt(n)+1)//(2 if max_width>=2 else 1)
    B=min(H,max_width**2 if max_gaps is None else max_gaps);ledger=[];family_checks=0
    def done(status,method,**kw):return dict(version='0.9.5-envelope',N=n,status=status,method=method,
           full_lifted_bound=H,final_budget=B,stages=ledger,family_checks=family_checks,seconds=perf_counter()-start,**kw)
    def factor(d,method,**kw):
        assert 1<d<n and n%d==0
        return done('FACTOR',method,factor=d,cofactor=n//d,**kw)
    if n in (2,5):return done('PRIME','base_prime')
    for p in (2,5):
        if n%p==0:return factor(p,'base_division')
    a=Envelope(n,max_width)
    for step in plan(n,max_width,B,cycles_cap,base_atlas):
        tick=perf_counter();cnt=a.extend(step['width']);seeds=a.seeds();d=gcd(seeds['fm'],n)
        s=dict(cycle=step['cycle'],period_envelope=a.width,seed_updates=cnt,total_events=a.i,seed_gcd=d,seed_s=perf_counter()-tick)
        ledger.append(s)
        if d>1:break
    # All earlier gcds are seed probes only; terminal scale dominates
    # all earlier scales for a fixed folded index cap.
    tick=perf_counter();m=a.m();s.update(m_bits=m.bit_length(),m_digest=digest(m),exponent_build_s=perf_counter()-tick)
    if d>1:r=dict(status='FULL' if d==n else 'FACTOR',prefix=0,gap=1,gcd=d,tiles=0,seconds=0)
    else:r=first_nonunit(n,B,backend,a.width,tile_rows,m,seeds,1)
    s.update(result=r,examined_prefix=r['prefix'])
    if r['status']=='NO_COLLISION':
        return done('PRIME','complete_lifted_bound') if B==H else done('UNKNOWN_LIFT_BUDGET','terminal_envelope_exhausted')
    j=r['gap'];d=r['gcd'];assert gcd(fib_pair(m*j,n)[0],n)==d
    w=dict(period_envelope=a.width,extra_index=j,m_digest=digest(m))
    if d<n:return factor(d,'partial_lifted_overlap',lifted_gap=j,witness=w)
    z=strip_blocks(n,j,m,a.multipliers);s['strip_checks']=z['strip_checks']
    if 'factor' in z:
        ix=z['witness_index'];assert gcd(fib_pair(ix,n)[0],n)==z['factor']
        # Exact witness represented compactly by hex (stripping usually
        # reduces it, cap on width prevents unbounded storage).
        return factor(z['factor'],'strip_full_lift',lifted_gap=j,witness_index_hex=hex(ix))
    L=z['common_rank'];lo=lower_bound(L)
    if lo*lo>n:return done('PRIME','common_family_bound',common_rank=L)
    for p in family_candidates(n,L):
        if family_checks>=max_family_checks:return done('UNKNOWN_FAMILY_BUDGET','common_family',common_rank=L)
        family_checks+=1
        if n%p==0:return factor(p,'common_family_divisor',common_rank=L)
    return done('PRIME','common_family_exhausted',common_rank=L)

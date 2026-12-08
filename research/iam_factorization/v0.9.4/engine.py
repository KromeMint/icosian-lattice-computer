"""Width-coupled recursive atlas lift with exact prefix transport."""
from math import isqrt,gcd
from time import perf_counter
from golden import fib_pair,lower_bound,family_candidates
from window_fold import first_nonunit
from lift_atlas import strip_full
from recursive_lift import Atlas,plan,carry_prefix

def solve(n,*,max_width=4096,max_gaps=None,tile_rows=None,max_family_checks=100000,backend='python',cycles_cap=6,base_atlas=200):
    if n<2 or min(max_width,cycles_cap,base_atlas)<1 or max_family_checks<0 or (max_gaps is not None and max_gaps<1) or (tile_rows is not None and tile_rows<1):
        raise ValueError('bad budget')
    start=perf_counter();H=(isqrt(n)+1)//2
    B=min(H,max_width**2 if max_gaps is None else max_gaps)
    ledger=[];certs=[];family_checks=0
    def done(status,method,**extra):
        return dict(version='0.9.4',N=n,status=status,method=method,full_lifted_bound=H,
                    final_budget=B,backend=backend,stages=ledger,family_checks=family_checks,
                    seconds=perf_counter()-start,**extra)
    def factor(d,method,**kw):
        assert 1<d<n and n%d==0
        if 'witness_gap' in kw:assert gcd(fib_pair(kw['witness_gap'],n)[0],n)==d
        return done('FACTOR',method,factor=d,cofactor=n//d,**kw)
    if n in (2,5):return done('PRIME','base_prime')
    for p in (2,5):
        if n%p==0:return factor(p,'base_division')
    a=Atlas(n)
    for step in plan(n,max_width,B,cycles_cap,base_atlas):
        tick=perf_counter();before=a.updates;t=a.extend(step['atlas_count']);seeds=a.seeds()
        m=a.m;J=step['budget'];carry=carry_prefix(m,certs)
        carry=min(J,carry)
        s=dict(step,m_bits=m.bit_length(),m_hex=hex(m),quotient_bits=t.bit_length(),
               seed_updates=a.updates-before,carried_prefix=carry,atlas_s=perf_counter()-tick)
        ledger.append(s)
        if carry==J:r=dict(status='NO_COLLISION',prefix=J,tiles=0,seconds=0)
        else:
            d=gcd(seeds['fm'],n)
            if d>1:
                assert carry==0
                r=dict(status='FULL' if d==n else 'FACTOR',prefix=0,gap=1,gcd=d,tiles=0,seconds=0)
            else:
                # One additional certified lifted gap from the seed overlap.
                carry=max(carry,1)
                r=first_nonunit(n,J,backend,step['width'],tile_rows,m,seeds,carry)
        s.update(result=r,examined_prefix=r['prefix'])
        certs.append((m,r['prefix']))
        if r['status']=='NO_COLLISION':
            if J==H:return done('PRIME','complete_lifted_bound')
            # If already at full planned budget but not H, still continue;
            # later atlas shells can contract additional ranks.
            continue
        j=r['gap'];d=r['gcd'];s['lifted_gap']=j
        assert gcd(fib_pair(m*j,n)[0],n)==d
        if d<n:return factor(d,'partial_lifted_overlap',lifted_gap=j,witness_gap=m*j,cycle=step['cycle'])
        z=strip_full(n,j,m,sorted(a.factors))
        if 'factor' in z:return factor(z['factor'],'strip_full_lift',lifted_gap=j,witness_gap=z['witness_gap'],cycle=step['cycle'])
        L=z['common_rank'];assert L>=3
        lo=lower_bound(L)
        if lo*lo>n:return done('PRIME','common_family_bound',common_rank=L)
        for p in family_candidates(n,L):
            if family_checks>=max_family_checks:return done('UNKNOWN_FAMILY_BUDGET','common_family',common_rank=L)
            family_checks+=1
            if n%p==0:return factor(p,'common_family_divisor',common_rank=L,cycle=step['cycle'])
        return done('PRIME','common_family_exhausted',common_rank=L)
    return done('UNKNOWN_LIFT_BUDGET','all_scheduled_scales_exhausted')

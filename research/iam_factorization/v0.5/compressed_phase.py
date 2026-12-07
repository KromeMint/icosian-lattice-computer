"""Exact compressed phase projection and segmented square filter.
No external dependencies. Nothing here assumes that a modular square is an
integer square. Native carrier labels are software addresses, not clock speed.
"""
from dataclasses import dataclass
from math import isqrt, gcd, prod
from time import perf_counter
from functools import lru_cache
import re
import argparse
import json
from paired_wheel import bounds
from signed_square import allowed_phases

@dataclass(frozen=True)
class Lane:
    residue: int
    period: int
    @property
    def address(self):
        return divmod(self.residue % 120,30)

def v2(n):
    if not n: raise ValueError("v2(0) undefined")
    return (n & -n).bit_length()-1

def square2(x,e):
    """Complete square criterion mod 2**e, including zero."""
    if e < 0: raise ValueError("negative exponent")
    d=x%(1<<e)
    if not d:return True
    v=v2(d)
    return v%2==0 and (d>>v)%(1<<min(3,e-v))==1

def dyadic_classes(N,e,projected=True,min_depth=3):
    """Return disjoint (r,j) meaning a=r mod 2**j. Ambient phase
    modulus 2**e; test square mod 2**(e+projected).
    """
    if N<=0 or N%2==0 or e<1 or not 0<=min_depth<=e:
        raise ValueError("positive odd N and valid dyadic depths required")
    E=e+int(projected)
    stack=[(0,0)];out=[];nodes=0
    while stack:
        r,j=stack.pop();nodes+=1
        known=min(E,j+1) if j else 0
        d=(r*r-N)%(1<<known)
        decision=None
        if d:
            v=v2(d)
            if v%2:decision=False
            elif known>=v+min(3,E-v):decision=square2(d,E)
            # A unit may already disagree with a necessary low bit.
            elif (d>>v)%(1<<min(known-v,3))!=1:decision=False
        elif known==E:decision=True
        if decision is False:continue
        if decision is True and j>=min_depth:
            out.append((r,j));continue
        if j==e:raise AssertionError("unresolved full phase")
        stack.append((r+(1<<j),j+1));stack.append((r,j+1))
    return tuple(sorted(out,key=lambda x:(x[1],x[0]))),nodes

def phase_classes(N,e,projected=True):
    """CRT with 3 and 5, H30 address fixed per lane. e>=3."""
    if e<3:raise ValueError("e>=3 to preserve native 120 addresses")
    classes,nodes=dyadic_classes(N,e,projected)
    lanes=[]
    for r,j in classes:
        h=1<<j
        for s in allowed_phases(N,15):
            x=r+h*((s-r)*pow(h,-1,15)%15)
            lanes.append(Lane(x,15*h))
    return tuple(sorted(lanes,key=lambda x:(x.period,x.residue))),nodes

def count_phases(lanes,M):
    assert all(M%lane.period==0 for lane in lanes)
    return sum(M//lane.period for lane in lanes)

def interval(N,k):
    if N<=0 or N%2==0 or k<2:raise ValueError("positive odd N, k>=2")
    B=bounds(N,k)
    if B is None:return None
    pmin=B[0]
    lo=isqrt(N);lo+=lo*lo<N
    hi=(pmin*pmin+N)//(2*pmin)
    return (lo,hi,B) if lo<=hi else None

@lru_cache(maxsize=256)
def repeat_bits(period,n):
    """1 + 2**period + ... through n bits, inclusive of bit zero."""
    count=(n+period-1)//period
    if not count:return 0
    if count==1:return 1
    return ((1<<(period*count))-1)//((1<<period)-1)

def base_mask(lanes,start,size):
    """OR disjoint congruence lanes in a numerical interval."""
    mask=0
    for lane in lanes:
        h=lane.period;r=(lane.residue-start)%h
        if r>=size:continue
        mask |= (repeat_bits(h,size-r)<<r)
    return mask

def prime_mask(N,p):
    return sum(1<<r for r in allowed_phases(N,p))

def prime_ok(p):
    return p>=2 and all(p%d for d in range(2,isqrt(p)+1))

def block_mask(lanes,prime_patterns,start,size):
    mask=base_mask(lanes,start,size)
    for p,pattern in prime_patterns:
        if not mask:break
        # Repeated mask covers the interval even after the phase shift.
        shift=start%p
        repeated=pattern*repeat_bits(p,size+shift)
        mask &= repeated>>shift
    return mask

OFFSETS=tuple(tuple(i for i in range(8) if x>>i&1) for x in range(256))
NONZERO=re.compile(rb'[^\x00]')
def set_positions(mask):
    """Sorted 1 positions; sparse bytes are skipped in C."""
    raw=mask.to_bytes((mask.bit_length()+7)//8,'little')
    for m in NONZERO.finditer(raw):
        j=m.start()*8
        for i in OFFSETS[raw[m.start()]]:yield j+i

def search(N,k,e=64,primes=(),limit=500_000,block_size=491520,
           max_span=1<<30,first=False,trace=False,projected=True):
    """Search ascending a. Two explicit budgets: square checks and span
    of sieve intervals processed. EXACT only after exhausting interval.
    """
    start=perf_counter()
    if block_size<1 or limit<0 or max_span<0:raise ValueError("invalid budget")
    if len(set(primes))!=len(primes) or any(p<7 or not prime_ok(p) for p in primes):
        raise ValueError("extra primes distinct, >=7")
    I=interval(N,k)
    lanes,nodes=phase_classes(N,e,projected)
    M=15*(1<<e)
    patterns=tuple((p,prime_mask(N,p)) for p in primes)
    stats=dict(modulus=M,projected=projected,phase_slots=count_phases(lanes,M),
               classes=len(lanes),dyadic_nodes=nodes,prime_count=len(primes),
               full_modulus=M*prod(primes),
               full_phase_slots=count_phases(lanes,M)*prod(pattern.bit_count() for p,pattern in patterns),
               checks=0,blocks=0,scanned=0,survivors=0,
               prep_s=perf_counter()-start,possible=0,trace=[])
    sol=[]
    def ret(status):
        return dict(status=status,factors=sorted(sol),**stats,elapsed_s=perf_counter()-start)
    if I is None:return ret('EXACT')
    lo,hi,B=I;stats['possible']=hi-lo+1
    if not lanes:return ret('EXACT')
    stop=min(hi+1,lo+max_span)
    # Fixed block advance: every lane whose period divides block_size
    # has an invariant relative mask. Larger lanes stay sparse.
    width=min(block_size,max(0,stop-lo))
    if not width:return ret('UNKNOWN_SPAN_BUDGET')
    stable=tuple(l for l in lanes if block_size%l.period==0)
    variable=tuple(l for l in lanes if block_size%l.period!=0)
    fixed=base_mask(stable,lo,width)
    repeats=tuple((p,pattern*repeat_bits(p,width+p)) for p,pattern in patterns)
    stats['prep_s']=perf_counter()-start
    last_a=lo;D=lo*lo-N
    for base in range(lo,stop,block_size):
        size=min(block_size,stop-base)
        mask=fixed | base_mask(variable,base,size)
        if size!=width:mask &= (1<<size)-1
        for p,repeated in repeats:
            if not mask:break
            mask &= repeated>>(base%p)
        stats['blocks']+=1;stats['scanned']+=size;stats['survivors']+=mask.bit_count()
        for i in set_positions(mask):
            if stats['checks']>=limit:return ret('UNKNOWN_CHECK_BUDGET')
            a=base+i;h=a-last_a
            D+=h*(2*last_a+h);last_a=a
            stats['checks']+=1
            b=isqrt(D)
            if trace and len(stats['trace'])<64:
                assert D==a*a-N
                clock,phase=divmod(a%120,30)
                stats['trace'].append(dict(a=a,signed_gap=D,jump=h,clock=clock,phase=phase))
            if b*b==D:
                p,q=a-b,a+b
                if B[0]<=p<=B[1] and B[2]<=q<=B[3]:
                    assert p*q==N
                    sol.append((p,q))
                    if first:return ret('FOUND')
    return ret('EXACT' if stop==hi+1 else 'UNKNOWN_SPAN_BUDGET')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('N',type=int);ap.add_argument('k',type=int)
    ap.add_argument('--e',type=int,default=64);ap.add_argument('--primes',type=int,nargs='*',default=[])
    ap.add_argument('--limit',type=int,default=500000);ap.add_argument('--max-span',type=int,default=1<<30)
    ap.add_argument('--block-size',type=int,default=491520);ap.add_argument('--first',action='store_true')
    ap.add_argument('--trace',action='store_true');a=ap.parse_args()
    print(json.dumps(search(a.N,a.k,a.e,a.primes,a.limit,a.block_size,a.max_span,a.first,a.trace),indent=2))

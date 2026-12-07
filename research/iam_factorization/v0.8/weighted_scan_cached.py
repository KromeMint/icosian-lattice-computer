"""v0.4 quotient-coordinate kernel generalized to explicit radicand,
interval, admissible lanes and an exact certificate callback.
"""
from math import isqrt
from time import perf_counter
import argparse,json
from compressed_phase import Lane,phase_classes,prime_ok,repeat_bits,set_positions
from signed_square import allowed_phases
from benchmark_compression import PRIMES

def ceildiv(a,b):return -(-a//b)

def index_bounds(r,h,lo,hi):
    """Inclusive a bounds => inclusive integer index bounds."""
    return ceildiv(lo-r,h),(hi-r)//h

def lane_model(lanes,lo,hi):
    """Drop lanes that cannot intersect this support interval."""
    return tuple(l for l in lanes if (lambda z:z[0]<=z[1])(index_bounds(l.residue,l.period,lo,hi)))

def fold_lanes(lanes,prime_sets,lo,hi,depth,minimum,node_cap=500_000):
    """Exact disjoint CRT refinement of dense lane support only.
    Descendants carry their folded prefix depth (unconsumed masks remain).
    No child without interval support survives.
    """
    stack=[(l.residue,l.period,0) for l in lanes];out=[];visits=0; inv_cache={}
    while stack:
        r,h,j=stack.pop();visits+=1
        if visits>node_cap:raise OverflowError("fold node cap")
        a,b=index_bounds(r,h,lo,hi)
        if a>b:continue
        if j>=depth or j>=len(prime_sets) or b-a+1<minimum:
            out.append((r,h,j));continue
        p,S=prime_sets[j];key=(h,p)
        if key not in inv_cache:inv_cache[key]=pow(h,-1,p)
        inv=inv_cache[key]
        stack.extend((r+h*((s-r)*inv%p),h*p,j+1) for s in S)
    return tuple(sorted(out)),visits

def scan(N,lo,hi,lanes,accept,e=64,primes=PRIMES,limit=500_000,max_span=1<<43,
           first=False,trace=False,chunk=262144,window=1<<21,
           projected=True,direct_cutoff=64,fold=2,fold_min=100_000,
           index_cap=1<<36,candidate_cap=2_000_000,fold_node_cap=500_000,prime_masks=None):
    start=perf_counter()
    if len(set(primes))!=len(primes) or any(p<7 or not prime_ok(p) for p in primes):
        raise ValueError('invalid primes')
    if min(limit,max_span,window,direct_cutoff,fold,fold_min,index_cap,candidate_cap,fold_node_cap)<0 or chunk<1:raise ValueError('invalid budgets')
    sol=set()
    if lo<0 or lo*lo<N:raise ValueError('interval below square root')
    stats=dict(checks=0,indexed_span=0,covered_span=0,possible=0,windows=0,
               index_blocks=0,small_index_tests=0,survivors=0,trace=[])
    def ret(status):
        return dict(status=status,factors=sorted(sol),**stats,elapsed_s=perf_counter()-start)
    if hi<lo:return ret('EXACT')
    stats['possible']=hi-lo+1
    stop=min(hi+1,lo+max_span)
    if stop<=lo:return ret('UNKNOWN_SPAN_BUDGET')
    active=lane_model(lanes,lo,stop-1)
    stats.update(classes=len(lanes),active_classes=len(active))
    # Common quotient mask per (period,prime): h*n mod p in S.
    # Shift it by n_start + h^-1*r instead of rebuilding per residue.
    prime_sets=tuple((p,frozenset(allowed_phases(N,p))) for p in primes) if prime_masks is None else tuple(prime_masks)
    if any(not S for p,S in prime_sets):
        stats['covered_span']=stop-lo
        return ret('EXACT' if stop==hi+1 else 'UNKNOWN_SPAN_BUDGET')
    prime_sets=tuple(sorted(prime_sets,key=lambda t:len(t[1])/t[0]))
    # Fold the selected prefix into the *period* of dense native lanes.
    # Use ascending prime sizes to limit branching, and density order for
    # the unfurled masks inside the resulting coordinate.
    fold_order=tuple(sorted(prime_sets))
    try:folded,visits=fold_lanes(active,fold_order,lo,stop-1,fold,fold_min,fold_node_cap)
    except OverflowError:return ret('UNKNOWN_FOLD_BUDGET')
    stats.update(folded_classes=len(folded),fold_nodes=visits,fold_depth=fold)
    templates={}; lane_params={}
    lane_data=[]
    for r,h,j in folded:
        key=(h,j)
        if key not in lane_params:
            tail=tuple(sorted(fold_order[j:],key=lambda t:len(t[1])/t[0]))
            laneset=tuple((p,pow(h,-1,p),S) for p,S in tail)
            lane_params[key]=(tail,laneset)
        tail,laneset=lane_params[key]
        shifts=tuple((p,(inv*r)%p) for p,inv,S in laneset)
        if h not in templates:
            a,b=index_bounds(r,h,lo,stop-1)
            width=min(chunk,max(0,ceildiv(stop-lo,h)))
            if width>direct_cutoff:
                templates[h]=tuple((p,sum(1<<((inv*s)%p) for s in S)*repeat_bits(p,width+p))
                                   for p,inv,S in laneset)
            else:templates[h]=()
        lane_data.append((r,h,shifts,tail))
    stats['template_periods']=len(templates);stats['prep_s']=perf_counter()-start
    last=lo;D=lo*lo-N
    begin=lo;step=window or stop-lo
    while begin<stop:
        end=min(stop,begin+step);valid=[];stats['windows']+=1
        for r,h,shifts,tail in lane_data:
            a,b=index_bounds(r,h,begin,end-1)
            if a>b:continue
            count=b-a+1
            if stats['indexed_span']+count>index_cap:return ret('UNKNOWN_INDEX_BUDGET')
            stats['indexed_span']+=count
            # Small sparse tails are treated as single explicit quotient
            # indices rather than allocating bit buffers for them.
            if count<=direct_cutoff:
                stats['small_index_tests']+=count
                for n in range(a,b+1):
                    x=r+h*n
                    if all(x%p in S for p,S in tail):
                        if len(valid)>=candidate_cap:return ret('UNKNOWN_CANDIDATE_BUDGET')
                        valid.append(x)
                continue
            masks=templates[h];assert len(masks)==len(tail)
            for base in range(a,b+1,chunk):
                size=min(chunk,b+1-base);stats['index_blocks']+=1
                mask=(1<<size)-1
                for (p,repeated),(p2,shift) in zip(masks,shifts):
                    assert p==p2
                    mask &= repeated>>((base+shift)%p)
                    if not mask:break
                if len(valid)+mask.bit_count()>candidate_cap:return ret('UNKNOWN_CANDIDATE_BUDGET')
                valid.extend(r+h*(base+i) for i in set_positions(mask))
        stats['covered_span']+=end-begin;stats['survivors']+=len(valid)
        for x in sorted(valid):
            if stats['checks']>=limit:return ret('UNKNOWN_CHECK_BUDGET')
            h=x-last;D+=h*(2*last+h);last=x
            stats['checks']+=1;b=isqrt(D)
            if trace and len(stats['trace'])<64:
                assert D==x*x-N
                c,j=divmod(x%120,30)
                stats['trace'].append(dict(a=x,signed_gap=D,jump=h,clock=c,phase=j))
            if b*b==D:
                pairs=accept(x,b)
                sol.update(pairs)
                if first and pairs:return ret('FOUND')
        begin=end;step*=2
    return ret('EXACT' if stop==hi+1 else 'UNKNOWN_SPAN_BUDGET')


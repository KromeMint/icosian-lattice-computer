"""Exact CRT interval support: meet in the middle with native address fold.

The method is a CRT modular interval join, not a new general factoring
complexity result. It emits only members of the selected partial wheel.
Full dyadic and residual prime conditions are then checked exactly.
"""
from bisect import bisect_left,bisect_right
from math import gcd,prod,isqrt
from dataclasses import dataclass
from time import perf_counter
import argparse,json
from compressed_phase import interval,phase_classes,square2,prime_ok
from signed_square import allowed_phases,paired_phase_projection
from benchmark_compression import PRIMES

def combine(parts):
    """Explicit CRT on one half only; no full Cartesian product."""
    m=1;R=[0]
    for n,S in parts:
        if gcd(m,n)!=1:raise ValueError('noncoprime moduli')
        inv=pow(m,-1,n)
        R=[r+m*((s-r)*inv%n) for r in R for s in S]
        m*=n
    return m,R

def split(parts):
    """Greedy balance by actual list cardinality, then put shorter first."""
    A=[];B=[];ca=cb=1
    for n,S in sorted(parts,key=lambda t:(-len(t[1]),t[0])):
        if ca<=cb:A.append((n,S));ca*=len(S)
        else:B.append((n,S));cb*=len(S)
    return (A,B) if ca<=cb else (B,A)

@dataclass
class Join:
    modulus:int
    X:list
    Y:list
    moduli:tuple
    sizes:tuple

def prepare(parts,cap=1_000_000):
    A,B=split(parts)
    ca,cb=prod(len(S) for _,S in A),prod(len(S) for _,S in B)
    if ca>cap or cb>cap:raise OverflowError('half-list cap')
    m,R=combine(A);n,S=combine(B);M=m*n
    # 1 is a legal empty-product modulus. All residues then equal zero.
    u=n*pow(n,-1,m) if m>1 else 0
    v=m*pow(m,-1,n) if n>1 else 0
    X=sorted(r*u%M for r in R)
    Y=sorted(s*v%M for s in S)
    return Join(M,X,Y+[s+M for s in Y],(m,n),(ca,cb))

def join_interval(J,lo,hi,counts,method='bisect'):
    """Inclusive interval, arbitrary signed endpoints, no output duplicates.
    A full cyclic period is never materialized. The interval may cross
    multiple period boundaries; the join is applied separately to each.
    Output is not sorted. X and duplicated Y are sorted.
    """
    if hi<lo:return
    M=J.modulus
    for b in range(lo//M,hi//M+1):
        L=max(lo-b*M,0);H=min(hi-b*M,M-1)
        # find x+y' in [L+M,H+M], y' is one of y,y+M
        C=L+M;D=H+M;offset=b*M-M
        counts['period_queries']+=1
        if method=='sweep':
            # X decreasing => both Y endpoints nondecreasing.
            Y=J.Y;l=h=0;ny=len(Y)
            for x in reversed(J.X):
                counts['row_queries']+=1
                while l<ny and Y[l]<C-x:l+=1
                h=max(h,l)
                while h<ny and Y[h]<=D-x:h+=1
                for y in Y[l:h]:yield offset+x+y
        else:
            Y=J.Y
            for x in J.X:
                counts['row_queries']+=1
                l=bisect_left(Y,C-x);h=bisect_right(Y,D-x,l)
                for y in Y[l:h]:yield offset+x+y

def make_parts(N,primes,base_e=3,projected=True):
    M=15*(1<<base_e)
    native=(paired_phase_projection(N,M) if projected else allowed_phases(N,M))
    return [(M,native)]+[(p,allowed_phases(N,p)) for p in primes]

def plan(N,primes,span,base_e=3,projected=True,join_count=None,cap=1_000_000):
    """Simple deterministic cost proxy, not proof of a runtime bound.
    Actual size density, not hidden factor information. Balance by
    cardinality. Auto count chooses minimum estimated range-join work.
    """
    ps=tuple(sorted(primes))
    if join_count is not None and not 0<=join_count<=len(ps):raise ValueError('invalid join count')
    parts=make_parts(N,ps,base_e,projected)
    choices=[]
    for t in range(len(ps)+1) if join_count is None else (join_count,):
        A,B=split(parts[:t+1]);ca=prod(len(S) for _,S in A);cb=prod(len(S) for _,S in B)
        if max(ca,cb)>cap:continue
        M=prod(m for m,_ in parts[:t+1])
        # Number of intersected periods bounded by 1+ceil(span/M).
        # Expected emitted candidates averaged over cyclic translations.
        turns=1+(span+M-1)//M
        z=(span*ca*cb+M-1)//M
        # Sorting and bisects approximate with a fixed log factor.
        score=2*(ca+cb)+turns*ca*(2+cb.bit_length()//4)+3*z
        choices.append((score,t,ca,cb,M,z))
    if not choices:raise OverflowError('no feasible join plan')
    score,t,ca,cb,M,z=min(choices)
    return parts[:t+1],parts[t+1:],dict(join_count=t,estimate=score,half_sizes=[ca,cb],join_modulus=M,estimated_emits=z)

def search(N,k,e=64,primes=PRIMES,limit=500_000,max_span=1<<35,
           first=False,trace=False,base_e=3,join_count=None,
           half_cap=1_000_000,emit_cap=20_000_000,method='bisect',
           window=0,projected=True):
    start=perf_counter()
    if len(set(primes))!=len(primes) or any(p<7 or not prime_ok(p) for p in primes):raise ValueError('invalid primes')
    if method not in ('bisect','sweep') or not 3<=base_e<=min(e,12) or min(limit,max_span,emit_cap,window,half_cap)<0:raise ValueError('invalid arguments')
    I=interval(N,k);sol=[]
    stats=dict(checks=0,period_queries=0,row_queries=0,emitted=0,dyadic_rejected=0,
               tail_rejected=0,survivors=0,queries=0,covered_span=0,possible=0,trace=[])
    def ret(status):
        return dict(status=status,factors=sorted(sol),**stats,elapsed_s=perf_counter()-start)
    if I is None:return ret('EXACT')
    lo,hi,B=I;stats['possible']=hi-lo+1
    stop=min(hi+1,lo+max_span)
    if stop<=lo:return ret('UNKNOWN_SPAN_BUDGET')
    try:
        selected,tail,P=plan(N,primes,stop-lo,base_e,projected,join_count,half_cap)
        J=prepare(selected,half_cap)
    except OverflowError:return ret('UNKNOWN_MEMORY_BUDGET')
    stats.update(P);stats['half_moduli']=J.moduli
    stats['join_primes']=[m for m,_ in selected[1:]]
    stats['native_base']=15*(1<<base_e)
    lanes,nodes=phase_classes(N,e,projected)
    # Exact high-depth dyadic lane membership. The base CRT contains
    # all projected mod-15 support; grouping by period avoids a large
    # second wheel or repeated valuation calculations.
    E=e+int(projected);dyadic_mask=(1<<E)-1
    # set membership of each remaining independent prime mask
    tail=tuple((p,frozenset(S)) for p,S in sorted(tail,key=lambda t:len(t[1])/t[0]))
    stats['classes']=len(lanes);stats['dyadic_nodes']=nodes
    stats['prep_s']=perf_counter()-start
    last=lo;D=lo*lo-N
    # One query over the entire bounded interval by default. For an
    # early first-factor task, an optional increasing window is exact.
    begin=lo;step=window or stop-lo
    while begin<stop:
        end=min(stop,begin+step);stats['queries']+=1
        valid=[]
        for a in join_interval(J,begin,end-1,stats,method):
            if stats['emitted']>=emit_cap:return ret('UNKNOWN_EMIT_BUDGET')
            stats['emitted']+=1
            for p,S in tail:
                if a%p not in S:
                    stats['tail_rejected']+=1;break
            else:
                # a*a-N is evaluated only for the survivors of tail.
                if not square2((a*a-N)&dyadic_mask,E):
                    stats['dyadic_rejected']+=1
                else:valid.append(a)
        stats['covered_span']+=end-begin
        stats['survivors']+=len(valid)
        for a in sorted(valid):
            if stats['checks']>=limit:return ret('UNKNOWN_CHECK_BUDGET')
            h=a-last;D+=h*(2*last+h);last=a
            stats['checks']+=1;b=isqrt(D)
            if trace and len(stats['trace'])<64:
                assert D==a*a-N
                clock,phase=divmod(a%120,30)
                stats['trace'].append(dict(a=a,signed_gap=D,jump=h,clock=clock,phase=phase))
            if b*b==D:
                p,q=a-b,a+b
                if B[0]<=p<=B[1] and B[2]<=q<=B[3]:
                    assert p*q==N;sol.append((p,q))
                    if first:return ret('FOUND')
        begin=end;step*=2
    return ret('EXACT' if stop==hi+1 else 'UNKNOWN_SPAN_BUDGET')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('N',type=int);ap.add_argument('k',type=int)
    ap.add_argument('--first',action='store_true');ap.add_argument('--trace',action='store_true')
    ap.add_argument('--join-count',type=int);ap.add_argument('--window',type=int,default=0)
    ap.add_argument('--max-span',type=int,default=1<<35);ap.add_argument('--method',choices=('bisect','sweep'),default='bisect')
    a=ap.parse_args(); print(json.dumps(search(a.N,a.k,first=a.first,trace=a.trace,
        join_count=a.join_count,window=a.window,max_span=a.max_span,method=a.method),indent=2))

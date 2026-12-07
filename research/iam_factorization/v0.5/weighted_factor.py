"""Exact weighted ratio search on top of IAM phase-coordinate scanner.
Fermat/Lawrence/Lehman weighting and rational approximation are prior art.
The implementation combines exact clipped ratio cells and native lanes.
"""
from math import gcd,isqrt
from fractions import Fraction
from time import perf_counter
from compressed_phase import phase_classes,Lane,interval,prime_ok
from signed_square import allowed_phases
from weighted_scan import scan
from ratio_atlas import atlas
from benchmark_compression import PRIMES
import argparse,json

def lanes_for(cell,e):
    if cell.scale==2:return phase_classes(cell.radicand,e)[0]
    # Reduced weights have opposite parity. x and y odd, C=4mnN=0 mod8.
    # x^2-C=1 mod8 for odd x, hence square modulo every 2-power.
    assert cell.radicand%8==0
    S=set(allowed_phases(cell.radicand,15))
    return tuple(Lane(r,120) for r in range(1,120,2) if r%15 in S)

def certificate(N,k,cell,x,y):
    if x*x-y*y!=cell.radicand:return ()
    # scale=2 -> x=a, y=b, scaled factors x+-y.
    # scale=1 -> doubled coordinate, scaled factors (x+-y)/2.
    if cell.scale==2:A,B=x-y,x+y
    else:
        if not (x&1 and y&1):return ()
        A,B=(x-y)//2,(x+y)//2
    m,n=cell.m,cell.n
    if A<=0 or A*B!=m*n*N:return ()
    L,H=1<<(k-1),(1<<k)-1;out=set()
    for a,b in ((A,B),(B,A)):
        if a%m or b%n:continue
        p,q=a//m,b//n
        if L<=p<=q<=H and p*q==N:
            t=Fraction(q,p)
            if cell.ratio_lo<=t<=cell.ratio_hi:
                if gcd(m*n,N)==1:
                    assert gcd(a,N)==p and gcd(b,N)==q
                out.add((p,q))
    return tuple(sorted(out))

def plan(N,k,Q,primes,e=64,fold=2):
    cells=atlas(N,k,Q);plans=[]
    for c in cells:
        if not c.span:continue
        # Actual projected lane density, plus the density of the first
        # fold primes. Score is a heuristic ordering, not a guarantee.
        ls=lanes_for(c,e)
        # Exact count of base-lane indices before any extra fold. No span loop.
        idx=sum(max(0,(c.hi-l.residue)//l.period+(l.residue-c.lo)//l.period+1) for l in ls)
        est=Fraction(idx)
        for p in tuple(sorted(primes))[:fold]:
            est*=Fraction(len(allowed_phases(c.radicand,p)),p)
        plans.append((est,c,ls,idx))
    return sorted(plans,key=lambda t:(t[0],t[1].span,t[1].m,t[1].n))

def search(N,k,Q=7,e=64,primes=PRIMES,first=True,trace=False,
           limit=500_000,max_total_span=1<<45,index_cap=1<<36,
           fold=2,fold_min=100_000,window=1<<21,chunk=262144,
           max_cells=100_000,auto=False):
    start=perf_counter()
    if Q<1 or e<3 or min(limit,max_total_span,index_cap,max_cells)<0 or fold<0:raise ValueError('bad budget')
    if len(set(primes))!=len(primes) or any(p<7 or not prime_ok(p) for p in primes):raise ValueError('bad primes')
    # Avoid materializing an absurdly large atlas before enforcing cap.
    if Q>1000:raise ValueError('Q<=1000 in this experimental implementation')
    # All candidates Q selected from N.bit_length only. Estimate a
    # simple packed-index work and per-cell cost; no secret factors.
    alternatives=[]
    if auto:
        for q in (1,3,5,7,11,15,23,31,47):
            if q>Q:continue
            P=plan(N,k,q,primes,e,fold)
            score=sum(z[0] for z in P)+len(P)*100_000
            alternatives.append((score,q,P))
        _,Q,P=min(alternatives,key=lambda z:(z[0],z[1]))
    else:P=plan(N,k,Q,primes,e,fold)
    stats=dict(Q=Q,cells_planned=len(P),cells_searched=0,
               possible=sum(c.span for _,c,_,_ in P),checks=0,indexed_span=0,
               covered_span=0,base_indexed_support=sum(idx for _,_,_,idx in P),
               records=[],trace=[],prep_s=perf_counter()-start)
    I=interval(N,k)
    stats['unweighted_span']=0 if I is None else I[1]-I[0]+1
    stats['chosen_by_estimate']=bool(auto)
    if alternatives:stats['plan_estimates']=[(q,str(score)) for score,q,_ in alternatives]
    sol=set()
    def ret(status):return dict(status=status,factors=sorted(sol),**stats,elapsed_s=perf_counter()-start)
    incomplete=False;reason=None
    for _,c,ls,_ in P:
        if stats['cells_searched']>=max_cells:return ret('UNKNOWN_CELL_BUDGET')
        if stats['covered_span']>=max_total_span:return ret('UNKNOWN_SPAN_BUDGET')
        if stats['indexed_span']>=index_cap:return ret('UNKNOWN_INDEX_BUDGET')
        stats['cells_searched']+=1
        r=scan(c.radicand,c.lo,c.hi,ls,lambda x,y:certificate(N,k,c,x,y),
               e=e,primes=primes,limit=limit-stats['checks'],
               max_span=max_total_span-stats['covered_span'],
               first=first,trace=trace,chunk=chunk,window=window,
               fold=fold,fold_min=fold_min,index_cap=index_cap-stats['indexed_span'])
        for z in ('checks','indexed_span','covered_span'):stats[z]+=r[z]
        rec=dict(m=c.m,n=c.n,ratio_lo=str(c.ratio_lo),ratio_hi=str(c.ratio_hi),
                 scale=c.scale,radicand=c.radicand,lo=c.lo,hi=c.hi,span=c.span,
                 status=r['status'],checks=r['checks'],indexed_span=r['indexed_span'],
                 covered_span=r['covered_span'],elapsed_s=r['elapsed_s'])
        stats['records'].append(rec)
        if trace:
            for tr in r['trace'][:max(0,64-len(stats['trace']))]:
                stats['trace'].append(dict(m=c.m,n=c.n,scale=c.scale,radicand=c.radicand,**tr))
        sol.update(r['factors'])
        if first and sol:return ret('FOUND')
        if r['status']!='EXACT':
            incomplete=True;reason=r['status']
            if r['status'] in ('UNKNOWN_CHECK_BUDGET','UNKNOWN_INDEX_BUDGET','UNKNOWN_SPAN_BUDGET'):
                return ret(r['status'])
    return ret(reason if incomplete else 'EXACT')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('N',type=int);ap.add_argument('k',type=int)
    ap.add_argument('--Q',type=int,default=15);ap.add_argument('--auto',action='store_true');ap.add_argument('--all',action='store_true')
    ap.add_argument('--trace',action='store_true');ap.add_argument('--fold',type=int,default=2)
    a=ap.parse_args();print(json.dumps(search(a.N,a.k,Q=a.Q,first=not a.all,trace=a.trace,fold=a.fold,auto=a.auto),indent=2))

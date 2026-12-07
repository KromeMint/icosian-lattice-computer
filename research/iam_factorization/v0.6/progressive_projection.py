"""Progressive portfolio over exact disjoint interval fragments.
Each weighted cell is scanned in ascending disjoint windows. An optional
identity-weight stream covers the original entire ratio support. All work
and budget counters are accumulated, not reset per window.
"""
from math import isqrt
from time import perf_counter
from fractions import Fraction
from dataclasses import dataclass
from ratio_atlas import Cell,ratio_bounds
from compressed_phase import interval,prime_ok
from weighted_factor import certificate
from paired_projection import plan,lanes_for,masks
from weighted_scan import scan
from benchmark_compression import PRIMES
from lane_index import ceildiv
import argparse,json

@dataclass
class Task:
    cell:Cell
    lanes:tuple
    cursor:int
    step:int
    identity:bool=False
    @property
    def done(self):return self.cursor>self.cell.hi

def search(N,k,Q=7,e=64,primes=PRIMES,fold=2,fold_min=100_000,
           limit=500_000,max_total_span=1<<45,index_cap=1<<36,
           base_index=1<<14,max_windows=100_000,identity=True,trace=False,promise=False):
    start=perf_counter()
    if Q<1 or Q>1000 or e<3 or base_index<1 or min(limit,max_total_span,index_cap,max_windows,fold,fold_min)<0:raise ValueError('invalid budget')
    if len(set(primes))!=len(primes) or any(p<7 or not prime_ok(p) for p in primes):raise ValueError('invalid primes')
    I=interval(N,k);stats=dict(Q=Q,cells_planned=0,windows=0,waves=0,
        possible=0,unweighted_span=0,checks=0,indexed_span=0,covered_span=0,
        identity_windows=0,records=[],trace=[],promise=promise)
    sol=[]
    def ret(status):return dict(status=status,factors=sol,**stats,elapsed_s=perf_counter()-start)
    if I is None:return ret('EXACT')
    P=plan(N,k,Q,primes,e,fold,promise)
    # A zero native count is an exact empty support certificate.
    tasks=[Task(c,ls,c.lo,max(1,ceildiv(base_index*c.span,idx)))
           for _,c,ls,idx in P if idx]
    stats['cells_planned']=len(tasks);stats['possible']=sum(c.span for _,c,_,_ in P)
    lo,hi,_=I;stats['unweighted_span']=hi-lo+1
    if identity:
        # One equal-weight stream gets approximately the aggregate initial
        # native index allowance of the weighted streams.
        l,u=ratio_bounds(N,k);c=Cell(1,1,l,u,2,N,lo,hi)
        ls=lanes_for(N,k,c,e,promise)
        idx=sum(max(0,(hi-a.residue)//a.period+(a.residue-lo)//a.period+1) for a in ls)
        if idx==0:return ret('EXACT')
        step=max(1,ceildiv(base_index*max(1,len(tasks))*c.span,idx))
        tasks.insert(0,Task(c,ls,lo,step,True))
    stats['prep_s']=perf_counter()-start
    while tasks:
        stats['waves']+=1
        for t in tasks:
            if t.done:continue
            if stats['windows']>=max_windows:return ret('UNKNOWN_WINDOW_BUDGET')
            if stats['covered_span']>=max_total_span:return ret('UNKNOWN_SPAN_BUDGET')
            if stats['indexed_span']>=index_cap:return ret('UNKNOWN_INDEX_BUDGET')
            c=t.cell;a=t.cursor;b=min(c.hi,a+t.step-1)
            r=scan(c.radicand,a,b,t.lanes,lambda x,y:certificate(N,k,c,x,y),
                   e=e,primes=primes,limit=limit-stats['checks'],
                   max_span=max_total_span-stats['covered_span'],first=True,trace=trace,
                   fold=fold,fold_min=fold_min,index_cap=index_cap-stats['indexed_span'],window=0,
                   prime_masks=masks(N,k,c,primes,promise))
            stats['windows']+=1;stats['identity_windows']+=int(t.identity)
            for z in ('checks','indexed_span','covered_span'):stats[z]+=r[z]
            stats['records'].append(dict(m=c.m,n=c.n,scale=c.scale,radicand=c.radicand,lo=a,hi=b,identity=t.identity,
                status=r['status'],checks=r['checks'],indexed_span=r['indexed_span'],
                covered_span=r['covered_span'],elapsed_s=r['elapsed_s']))
            if trace:
                for tr in r['trace'][:max(0,64-len(stats['trace']))]:stats['trace'].append(dict(m=c.m,n=c.n,scale=c.scale,radicand=c.radicand,**tr))
            if r['status']=='FOUND':sol.extend(r['factors']);return ret('FOUND')
            if r['status']!='EXACT':return ret(r['status'])
            t.cursor=b+1;t.step*=2
            if t.identity and t.done:return ret('EXACT')
        tasks=[t for t in tasks if not t.done]
        if not any(not t.identity for t in tasks):return ret('EXACT')
    return ret('EXACT')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('N',type=int);ap.add_argument('k',type=int);ap.add_argument('--Q',type=int,default=7)
    ap.add_argument('--fold',type=int,default=2);ap.add_argument('--trace',action='store_true')
    a=ap.parse_args();print(json.dumps(search(a.N,a.k,Q=a.Q,fold=a.fold,trace=a.trace),indent=2))

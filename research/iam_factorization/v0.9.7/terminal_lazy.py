"""Post-preregistration optimization: exact binary-stream and lazy query schedule.
Same catalogue order and same cap as terminal scheduler; no witness data.
Does not overwrite the original tested scheduler."""
import json,sys
from math import gcd
from time import perf_counter
from scheduler import Query,SPECS,phases,strip_alias,cost
from envelope import events_through,product
from golden_fold import mul,ONE

class StreamQuery(Query):
    def power(self,z,k):
        # Left-to-right streaming avoids allocating O(bitlength(k)) shifted
        # copies of a multi-hundred-thousand-bit lift exponent.
        r=ONE
        for bit in bin(k)[2:]:
            r=self.R.mul(r,r) if self.R is not None else mul(r,r,self.N)
            if bit=='1':r=self.R.mul(r,z) if self.R is not None else mul(r,z,self.N)
        return r

def solve(N,*,lift_width=256,fold_width=64,max_gaps=4096,backend='gmp'):
    if N<2 or lift_width<2 or min(fold_width,max_gaps)<1:raise ValueError('bad parameter')
    start=perf_counter();ledger=[];work=0
    def out(status,**kw):return dict(version='0.9.7-lazy-replay',N=N,status=status,
        lift_width=lift_width,fold_width=fold_width,max_gaps=max_gaps,policy='all',mode='lazy_terminal',
        seconds=perf_counter()-start,fold_work=work,ledger=ledger,**kw)
    def factor(d,**kw):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**kw)
    if N%2==0:return factor(2,method='base') if N>2 else out('UNKNOWN')
    E=events_through(lift_width);i=0;M=1;all_m=[];stages=[]
    for W,_ in phases(lift_width,max_gaps,'terminal'):
        old=i
        while i<len(E) and E[i][0]<=W:i+=1
        ev=[p for _,p in E[old:i]];h=product(ev);M*=h;all_m.extend(ev)
        stages.append((W,h,M,i))
    Q=[StreamQuery(N,z) for z in SPECS]
    for q in Q:
        d=q.bad()
        if 1<d<N:return factor(d,method='base_geometry',arm=q.name)
        if d==N:q.retired=True
    def collision(q,W,j,d,M,events):
        assert q.witness(M*q.extra*j)==d
        if d<N:return factor(d,method='closure',arm=q.name,W=W,gap=j,extra=q.extra)
        a=strip_alias(q,M,j,events)
        ledger.append(dict(action='strip',arm=q.name,W=W,gap=j,**a))
        if 'factor'in a:return factor(a['factor'],method='strip',arm=q.name,W=W,gap=j,extra=q.extra,witness_hex=a['witness_hex'])
        q.retired=True
    for q in Q:
        if q.retired:continue
        for W,h,M,i in stages:
            t=perf_counter();q.U=q.power(q.U,h);U=q.query_state();d=gcd(U[1],N)
            ledger.append(dict(action='lift',arm=q.name,W=W,gcd=d,seconds=perf_counter()-t))
            if d>1:
                ans=collision(q,W,1,d,M,all_m[:i])
                if ans:return ans
                break
            q.prefix=1
        if q.retired:continue
        if max_gaps==1:continue
        c=cost(q.prefix,max_gaps,fold_width);work+=c;q.work+=c
        a=q.scan(max_gaps,fold_width,backend,U);q.prefix=a['prefix']
        ledger.append(dict(action='fold',arm=q.name,W=W,cap=max_gaps,work=c,**a))
        if a['status']!='NO_COLLISION':
            ans=collision(q,W,a['gap'],a['gcd'],M,all_m[:i])
            if ans:return ans
    return out('UNKNOWN',states=[dict(arm=q.name,prefix=q.prefix,retired=q.retired,W=lift_width,work=q.work) for q in Q])

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('N',type=int)
    for name,default in [('lift-width',256),('fold-width',64),('max-gaps',4096)]:p.add_argument('--'+name,type=int,default=default)
    p.add_argument('--backend',choices=['gmp','python'],default='gmp')
    print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))

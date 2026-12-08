"""Exploratory post-preregistration synchronous twin-chord trace comparison.
A and B now evolve simultaneously; no requirement for individual return.
Exact determinant identity: det(L_etaA^j R_etaB^-j-I)=(TrA_j-TrB_j)^2.
This reference kernel scans directly, not yet folded."""
from math import gcd
from functools import lru_cache
from itertools import combinations
from time import perf_counter
from twin_geometry import clocks,local,data,conj,qmul,trace,finite,cg,Z
from twin_fold import Ring
from envelope import events_through,product
@lru_cache(None)
def pairs():
    C=clocks();seen={}
    for step in range(1,6):
        for i,j in combinations(range(4),2):
            A=local(C[i],0,step)
            for phase in range(30):
                B=local(C[j],phase,step)
                a,b=[data(qmul(A,u)) for u in (B,conj(B))]
                if any(s==Z or D==Z for s,D,q in (a,b)):continue
                x,y=trace(*a[:2]),trace(*b[:2])
                if x==y or finite(x) or finite(y):continue
                key=min(tuple(sorted((x,y))),tuple(sorted((cg(x),cg(y)))))
                if key not in seen:seen[key]=dict(id=len(seen),step=step,clocks=(i,j),phase=phase,A=a,B=b)
    return tuple(seen.values())
def tpower(R,t,k):
    a,b=(2,0),t
    for bit in bin(k)[2:]:
        x=R.ks(R.km(a,a),(2,0));y=R.ks(R.km(a,b),t);z=R.ks(R.km(b,b),(2,0))
        a,b=(y,z) if bit=='1' else (x,y)
    return a
def tr(R,s,D):
    ss=R.km(s,s);d=R.ks(ss,D)
    return R.km(R.ka(d,d),R.kinv(R.ka(ss,D)))
def solve(N,*,lift_width=256,max_gaps=4096):
    start=perf_counter();ledger=[];R=Ring(N,(0,0));M=product(p for _,p in events_through(lift_width))
    def out(status,**kw):return dict(version='cross-phase-reference',N=N,status=status,lift_width=lift_width,max_gaps=max_gaps,
        seconds=perf_counter()-start,ledger=ledger,**kw)
    def factor(d,**kw):assert 1<d<N and N%d==0;return out('FACTOR',factor=d,cofactor=N//d,**kw)
    for a in pairs():
        ts=[];bad=1;row=dict(id=a['id'],prefix=0,full_aliases=0);ledger.append(row)
        for s,D,q in (a['A'],a['B']):
            s,D=R.kred(s),R.kred(D);Q=R.ka(R.km(s,s),D)
            d=gcd(10*R.knorm(D)*R.knorm(Q),N)
            if 1<d<N:return factor(d,method='singular',pair=a['id'])
            if d==N:bad=N;break
            ts.append(tr(R,s,D))
        if bad==N:row['status']='DEGENERATE';continue
        u,v=[tpower(R,t,M) for t in ts]
        if u==v:row['status']='IDENTICAL_LIFTED_TRACE';continue
        x,y=(2,0),u;z,w=(2,0),v
        for lo in range(1,max_gaps+1,64):
            vals=[];P=1
            for j in range(lo,min(max_gaps+1,lo+64)):
                a0=R.knorm(R.ks(y,w));vals.append(a0);P=P*a0%N
                x,y=y,R.ks(R.km(u,y),x);z,w=w,R.ks(R.km(v,w),z)
            d=gcd(P,N)
            if d>1:
                for j,a0 in enumerate(vals,lo):
                    d=gcd(a0,N)
                    if 1<d<N:
                        h=R.ks(tpower(R,ts[0],M*j),tpower(R,ts[1],M*j))
                        assert R.kgcd(h)==d
                        row['prefix']=j-1;row['status']='FACTOR'
                        return factor(d,method='cross_trace',pair=a['id'],gap=j)
                    if d==N:row['full_aliases']+=1
            row['prefix']=min(max_gaps,lo+63)
        row['status']='NO_PROPER_FACTOR'
    return out('UNKNOWN')
if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('--lift-width',type=int,default=256);p.add_argument('--max-gaps',type=int,default=4096)
    print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))

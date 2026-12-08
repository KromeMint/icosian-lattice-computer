"""Exploratory post-preregistration acceleration.
Canonical golden trace lift, reconstruct norm-one spectral plane at terminal scale.
Trace values and fold witness support are identical to rectangle.py."""
from math import gcd
from time import perf_counter
from rectangle import grect, get_states
from twin_fold import Ring,KONE
from cross_phase import pairs,tr
from twin_geometry import trace,cg
from envelope import events_through,product
def tp(R,t,k):
    a,b=(2,0),t
    for bit in bin(k)[2:]:
        y=R.ks(R.km(a,b),t)
        if bit=='1':a,b=y,R.ks(R.km(b,b),(2,0))
        else:a,b=R.ks(R.km(a,a),(2,0)),y
    return a
def conj(t,N):return ((t[0]+t[1])%N,-t[1]%N)
def solve(N,*,lift_width,max_width,pair_limit=None,progress=False):
    start=perf_counter();ledger=[];R=Ring(N,(0,0));cache={};E=events_through(lift_width);stages=[];i=0;W=1;M=1
    while W<lift_width:
        W=min(2*W,lift_width);k=i
        while i<len(E) and E[i][0]<=W:i+=1
        h=product(p for _,p in E[k:i]);M*=h;stages.append((W,h))
    def out(status,**k):return dict(version='0.9.10-cached',N=N,status=status,lift_width=lift_width,max_width=max_width,seconds=perf_counter()-start,unique_trace_lifts=len(cache),ledger=ledger,**k)
    def factor(d,**k):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**k)
    def lift(s,D):
        exact=trace(s,D);key=min(exact,cg(exact));flip=exact!=key
        if key not in cache:
            t=tr(R,R.kred(s),R.kred(D))
            if flip:t=conj(t,N)
            seq=[t]
            for W,h in stages:t=tp(R,t,h);seq.append(t)
            cache[key]=seq
        seq=cache[key]
        return [conj(t,N) for t in seq] if flip else seq
    for pair in pairs()[:pair_limit]:
        stats=dict(pair=pair['id'],rows=0,nonunit_rows=0,refinements=0,aliases=0,complete_width=0,covered=0,lifts=[]);ledger.append(stats)
        d,S=get_states(N,pair)
        if 1<d<N:return factor(d,method='singular',pair=pair['id'])
        if not S:stats['status']='DEGENERATE';continue
        a,b=[lift(s,D) for s,D,q in (pair['A'],pair['B'])]
        for (W,h),u,v in zip(stages,a[1:],b[1:]):
            vals=[R.kgcd(R.ks((2,0),u)),R.kgcd(R.ks((2,0),v)),R.kgcd(R.ks(u,v))]
            stats['lifts'].append([W,*vals])
            for k,d in enumerate(vals):
                if 1<d<N:return factor(d,method='lift_seed',pair=pair['id'],W=W,channel=k)
        def spectral(t):
            c=R.km(t,(pow(2,-1,N),0));D=R.ks(KONE,R.km(c,c));T=Ring(N,D);g=c+KONE
            assert T.norm(g)==KONE
            return T,g
        RA,ga=spectral(a[-1]);RB,gb=spectral(b[-1])
        r=grect(RA,ga,RB,gb,max_width,stats)
        if not r:
            stats['status']='NO_PROPER_FACTOR'
            if progress:
                import sys
                print(pair['id'],stats['complete_width'],round(perf_counter()-start,3),file=sys.stderr,flush=True)
            continue
        i,j,d=r
        assert R.kgcd(R.ks(tp(R,a[0],M*i),tp(R,b[0],M*j)))==d
        stats['status']='FACTOR'
        return factor(d,method='rectangle',pair=pair['id'],i=i,j=j)
    return out('UNKNOWN')
if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('--lift-width',type=int,required=True);p.add_argument('--max-width',type=int,required=True);p.add_argument('--pair-limit',type=int);p.add_argument('--progress',action='store_true')
    print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))

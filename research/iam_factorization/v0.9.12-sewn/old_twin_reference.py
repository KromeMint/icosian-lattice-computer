"""Twin orientation states constructed from two ordered h30 chord pairs.
Advance paired states in lockstep, fold each channel after the shared lift.
No factor oracle. Full aliases are not given the rational single-order retirement theorem."""
from math import gcd
from time import perf_counter
from twin_geometry import paired_plan
from twin_fold import Ring,first_nonunit
from envelope import events_through,product

def solve(N,*,lift_width=256,fold_width=64,max_gaps=4096,backend='gmp'):
    if N<3 or N%2==0 or min(lift_width,fold_width,max_gaps)<1:raise ValueError('odd composite >=3, positive settings')
    t=perf_counter();ledger=[]
    def out(status,**k):return dict(version='0.9.9-twin',N=N,status=status,lift_width=lift_width,fold_width=fold_width,
        max_gaps=max_gaps,seconds=perf_counter()-t,ledger=ledger,**k)
    def result(d,**k):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**k)
    events=events_through(lift_width);W=min(32,lift_width);i=0;M=1;stages=[]
    while True:
        old=i
        while i<len(events) and events[i][0]<=W:i+=1
        h=product(p for _,p in events[old:i]);M*=h;stages.append((W,h,M))
        if W==lift_width:break
        W=min(W*2,lift_width)
    for group in paired_plan():
        row={k:v for k,v in group.items() if k!='channels'};row['channels']=[]
        ledger.append(row);states=[]
        for a in group['channels']:
            R=Ring(N,a['D']);base=R.kred(a['s'])+(1,0)
            log=dict(id=a['id'],reverse=a['reverse'],s=a['s'],D=a['D'],lifts=[]);row['channels'].append(log)
            d=gcd(10*R.knorm(R.D)*R.knorm(R.norm(base)),N)
            if 1<d<N:return result(d,method='singular_geometry',arm=a['id'])
            if d==N:log['status']='DEGENERATE';continue
            states.append(dict(R=R,base=base,U=base,log=log,id=a['id'],live=True))
        for W,h,e in stages:
            for z in states:
                if not z['live']:continue
                R=z['R'];z['U']=R.power(z['U'],h);d=R.kgcd(z['U'][2:])
                z['log']['lifts'].append(dict(W=W,gcd=d))
                if 1<d<N:
                    assert R.kgcd(R.power(z['base'],e)[2:])==d
                    return result(d,method='twin_seed',arm=z['id'],W=W,gap=1)
                if d==N:
                    # An all-modulus norm zero may involve different split
                    # embeddings. Direct coefficient gcd may distinguish them.
                    d0=gcd(gcd(*z['U'][2:]),N)
                    if 1<d0<N:return result(d0,method='twin_embedding',arm=z['id'],W=W,gap=1)
                    z['log']['status']='FULL_ALIAS_UNRESOLVED';z['live']=False
        for z in states:
            if not z['live']:continue
            R=z['R'];f=first_nonunit(R,z['U'],max_gaps,fold_width,backend)
            z['log']['fold']=f;z['log']['status']=f['status']
            if f['status']=='NO_COLLISION':continue
            j,d=f['gap'],f['gcd'];v=R.power(z['base'],M*j)[2:]
            assert R.kgcd(v)==d
            if 1<d<N:return result(d,method='twin_fold',arm=z['id'],W=lift_width,gap=j)
            d0=gcd(gcd(*v),N)
            if 1<d0<N:return result(d0,method='twin_embedding',arm=z['id'],W=lift_width,gap=j)
            z['log']['status']='FULL_ALIAS_UNRESOLVED'
    return out('UNKNOWN')

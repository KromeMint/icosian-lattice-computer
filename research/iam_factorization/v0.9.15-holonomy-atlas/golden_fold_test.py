"""Matched native golden/conjugate rail folds, exact 9-lane kernel."""
from golden_rails import catalogue
from twin_fold import Ring,first_nonunit
from sewn_solver import stages
from math import gcd
from time import perf_counter
from pathlib import Path
import json
from fractions import Fraction
from collections import Counter

def solve(n,W,L):
    t=perf_counter();ev,ss=stages(W);M=ss[-1][2];ledger=[]
    def done(status,**kw):return dict(N=n,status=status,W=W,L=L,seconds=perf_counter()-t,ledger=ledger,**kw)
    for i,w in enumerate(catalogue()['words']):
        R=Ring(n,w['D']);base=R.kred(w['s'])+(1,0);U=base
        log=dict(id=i,trace=list(map(str,w['t'])),source=w['source'],word=w['word'],lifts=[])
        ledger.append(log)
        d=gcd(10*R.knorm(R.D)*R.knorm(R.norm(base)),n)
        if 1<d<n:return done('FACTOR',factor=d,method='singular',id=i)
        if d==n:log['status']='DEGENERATE';continue
        collision=False
        for width,h,e,k in ss:
            U=R.power(U,h);d=R.kgcd(U[2:]);log['lifts'].append([width,d])
            if d>1:
                assert R.kgcd(R.power(base,e)[2:])==d
                if d<n:return done('FACTOR',factor=d,method='golden_lift',id=i,Witness=[width,1])
                d0=gcd(gcd(*U[2:]),n)
                if 1<d0<n:return done('FACTOR',factor=d0,method='embedding',id=i,Witness=[width,1])
                log['status']='FULL_ALIAS_UNRESOLVED';collision=True;break
        if collision:continue
        f=first_nonunit(R,U,L*L,L,'gmp',prefix=1)
        log['fold']=f;log['status']=f['status']
        if f['status']=='NO_COLLISION':continue
        j,d=f['gap'],f['gcd'];v=R.power(base,M*j)[2:]
        assert R.kgcd(v)==d
        if 1<d<n:return done('FACTOR',factor=d,method='golden_fold',id=i,Witness=[W,j])
        d0=gcd(gcd(*v),n)
        if 1<d0<n:return done('FACTOR',factor=d0,method='embedding',id=i,Witness=[W,j])
        log['status']='FULL_ALIAS_UNRESOLVED'
    return done('UNKNOWN')
if __name__=='__main__':
    A=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text())
    C=catalogue();print('golden rails',len(C['words']),flush=True)
    Path('golden_catalogue.json').write_text(json.dumps(C,default=str,separators=(',',':')))
    out=[]
    for x in A:
        n=x['residual'];r=solve(n,4096,1024)
        if r['status']=='FACTOR':assert 1<r['factor']<n and n%r['factor']==0
        print(str(x['parent'])[:10],n.bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter(w['status'] for w in r['ledger'] if 'status' in w)),flush=True)
        out.append(dict(parent=x['parent'],neighbor=x['neighbor'],residual=n,result=r))
        Path('golden_residuals.json').write_text(json.dumps(out,separators=(',',':')))

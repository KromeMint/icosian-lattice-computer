"""Independent-axis t vs sigma(t) on the native uncollapsed golden rail.
Use the exact existing 9-lane rectangle, including nonidentity collisions.
"""
from golden_rails import catalogue
from golden_rank_lift import atlas
from twin_geometry import trace,data,cg
from sewn_geometry import sewings,tau
from twin_fold import Ring,KONE
from cross_phase import tpower
from sewn_solver import stages
from rectangle import grect
from fractions import Fraction
from pathlib import Path
from time import perf_counter
from math import gcd
import json,multiprocessing as mp

def verify_geometry():
    for w in catalogue()['words']:
        for s in sewings():
            assert trace(*data(tau(w['q'],*s))[:2])==cg(w['t'])

def solve(n,W=4096,L=1024,prime_bound=16384):
    t0=perf_counter();R=Ring(n,(0,0));ev,ss=stages(W);M=ss[-1][2]
    A=atlas(W,prime_bound) if prime_bound else None;ledger=[]
    def done(status,**kw):return dict(N=n,status=status,W=W,L=L,prime_bound=prime_bound,seconds=perf_counter()-t0,ledger=ledger,**kw)
    def sigma(t):return ((t[0]+t[1])%n,-t[1]%n)
    def spectral(t):
        c=R.km(t,(pow(2,-1,n),0));D=R.ks(KONE,R.km(c,c));S=Ring(n,D);g=c+KONE
        assert S.norm(g)==KONE
        return S,g
    for i,w in enumerate(catalogue()['words']):
        ts=w['t'];row=dict(id=i,trace=list(map(str,ts)),source=w['source'],word=w['word'],lifts=[],rows=0,nonunit_rows=0,refinements=0,aliases=0,complete_width=0,covered=0);ledger.append(row)
        if cg(ts)==tuple(-v for v in ts):
            row['status']='EVEN_SIGN_ALIAS';continue
        S=Ring(n,w['D']);base=S.kred(w['s'])+(1,0)
        d=gcd(10*S.knorm(S.D)*S.knorm(S.norm(base)),n)
        if 1<d<n:return done('FACTOR',factor=d,method='singular',id=i)
        if d==n:row['status']='DEGENERATE';continue
        a=tuple(v.numerator*pow(v.denominator,-1,n)%n for v in ts);u=a;E=1
        schedule=[(f'W{width}',h) for width,h,_,_ in ss]
        if A:schedule += [(f'p{p}',m) for p,m in A['rows'][i]['history']]
        for name,h in schedule:
            E*=h;u=tpower(R,u,h);v=sigma(u);d=R.kgcd(R.ks(u,v));row['lifts'].append([name,d])
            if 1<d<n:
                assert R.kgcd(R.ks(tpower(R,a,E),tpower(R,sigma(a),E)))==d
                return done('FACTOR',factor=d,method='conjugate_seed',id=i,stage=name,exponent_bits=E.bit_length())
        v=sigma(u)
        if u==v:
            row['status']='IDENTICAL_LIFTED_TRACE';continue
        RA,ga=spectral(u);RB,gb=spectral(v)
        r=grect(RA,ga,RB,gb,L,row)
        if r:
            k,j,d=r
            assert R.kgcd(R.ks(tpower(R,a,E*k),tpower(R,sigma(a),E*j)))==d
            return done('FACTOR',factor=d,method='conjugate_rectangle',id=i,i=k,j=j,exponent_bits=E.bit_length())
        row['status']='NO_PROPER_FACTOR'
    return done('UNKNOWN')
def worker(x):
    r=solve(x['residual'])
    if r['status']=='FACTOR':assert 1<r['factor']<x['residual'] and x['residual']%r['factor']==0
    return dict(parent=x['parent'],neighbor=x['neighbor'],residual=x['residual'],result=r)
if __name__=='__main__':
    t=perf_counter();verify_geometry();A=atlas(4096,16384);print('verified all six sewings for',len(catalogue()['words']),'golden source phases; atlas seconds',perf_counter()-t,flush=True)
    rows=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text());out=[];a=perf_counter()
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,rows):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),flush=True)
            Path('conjugate_rect_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-a,flush=True)

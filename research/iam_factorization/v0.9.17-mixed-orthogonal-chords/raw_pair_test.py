"""Matched shared lift for direct native phase pairs, not necessarily conjugates."""
from pathlib import Path
from fractions import Fraction as F
from time import perf_counter
from math import gcd,prod
from collections import Counter
import json,multiprocessing as mp
import shared_lift as S
from twin_fold import Ring
from cross_phase import tpower
from rectangle import grect
from rational_rect import stats
C=json.loads(Path('raw_pair_catalogue.json').read_text())
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
S.E=E
S.C=dict(words=[],pairs=[p|dict(t=tuple(map(F,p['t']))) for p in C['pairs']],golden=[])
P=[(tuple(map(F,p['t'][0])),tuple(map(F,p['t'][1]))) for p in C['direct_pairs']]
def solve(n,L=1024):
    start=perf_counter()
    rr=S.solve(n,L)
    if rr['status']=='FACTOR':return rr|dict(channel='rational')
    ledger=rr['ledger']
    G=Ring(n,(0,0));cache={}
    def result(status,**kw):return dict(N=n,status=status,E_bits=E.bit_length(),L=L,seconds=perf_counter()-start,ledger=ledger,**kw)
    def factor(d,**kw):assert 1<d<n and n%d==0;return result('FACTOR',factor=d,channel='direct_pair',**kw)
    def lift(t):
        if t not in cache:
            x=tuple(v.numerator*pow(v.denominator,-1,n)%n for v in t)
            cache[t]=tpower(G,x,E)
        return cache[t]
    def spectral(t):
        c=G.km(t,(pow(2,-1,n),0));R=Ring(n,G.ks((1,0),G.km(c,c)));g=c+(1,0)
        assert R.norm(g)==(1,0);return R,g
    for i,(t,u) in enumerate(P):
        row=dict(kind='direct_pair',id=i,traces=[list(map(str,v)) for v in (t,u)],**stats());ledger.append(row)
        d=gcd(prod(v.denominator for x in (t,u) for v in x)*10,n)
        if 1<d<n:return factor(d,method='direct_pair_denominator',id=i)
        if d==n:row['status']='DEGENERATE';continue
        ds=[]
        for x in (t,u):
            a=tuple(v.numerator*pow(v.denominator,-1,n)%n for v in x)
            ds.append(G.kgcd(G.ks(G.km(a,a),(4,0))))
        if any(1<d<n for d in ds):return factor(next(d for d in ds if 1<d<n),method='direct_pair_discriminant',id=i)
        if n in ds:row['status']='DEGENERATE';continue
        a,b=lift(t),lift(u)
        d=G.kgcd(G.ks(a,b))
        if 1<d<n:return factor(d,method='direct_pair_seed',id=i,i=1,j=1)
        if a==b:row['status']='IDENTICAL_LIFTED_TRACE';continue
        RA,ga=spectral(a);RB,gb=spectral(b)
        r=grect(RA,ga,RB,gb,L,row)
        if r:
            k,j,d=r;assert G.kgcd(G.ks(tpower(G,a,k),tpower(G,b,j)))==d
            return factor(d,method='direct_pair_rectangle',id=i,i=k,j=j)
        row['status']='NO_PROPER_FACTOR'
    return result('UNKNOWN')
def worker(x):
    r=solve(x['residual']);return {k:v for k,v in x.items() if k!='result'}|dict(result=r)
if __name__=='__main__':
    inputs=json.loads(Path('../v0.9.16-orthogonal-atlas/orthogonal_results.json').read_text())
    print('matched E',E.bit_length(),'L 1024','rational pairs',len(S.C['pairs']),'direct golden/mixed pairs',len(P),flush=True)
    t=perf_counter();out=[]
    with mp.get_context('fork').Pool(6) as pool:
        for x in pool.imap_unordered(worker,inputs):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter((s['kind'],s.get('status')) for s in r['ledger'])),flush=True)
            Path('raw_pair_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-t,flush=True)

"""Complete-coverage and independent witness audit for the mixed chord tests."""
from fractions import Fraction as F
from math import gcd,prod
from pathlib import Path
from collections import Counter
import json
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
relations=json.loads(Path('phase_relations.json').read_text())
def kadd(a,b,N):return ((a[0]+b[0])%N,(a[1]+b[1])%N)
def kmul(a,b,N):return ((a[0]*b[0]+a[1]*b[1])%N,(a[0]*b[1]+a[1]*b[0]+a[1]*b[1])%N)
def ksub(a,b,N):return ((a[0]-b[0])%N,(a[1]-b[1])%N)
def knorm(a,N):return (a[0]*a[0]+a[0]*a[1]-a[1]*a[1])%N
def tpower(t,k,N):
    # independent 2x2 companion matrix over Z_N[phi], not the trace recurrence
    def mm(A,B):
        return tuple(kadd(kmul(A[2*i],B[j],N),kmul(A[2*i+1],B[2+j],N),N) for i in range(2) for j in range(2))
    z=(0,0);o=(1,0);A=(t,(-1%N,0),o,z);R=(o,z,z,o)
    while k:
        if k&1:R=mm(R,A)
        A=mm(A,A);k>>=1
    return kadd(R[0],R[3],N)
def mod(t,N):return tuple(v.numerator*pow(v.denominator,-1,N)%N for v in t)
def verify_factor(C,r):
    N=r['N'];d=r['factor'];assert 1<d<N and N%d==0
    method=r['method'];kind='direct_pair' if r.get('channel')=='direct_pair' else 'rational_pair'
    p=C['direct_pairs' if kind=='direct_pair' else 'pairs'][r['id']]
    ts=[tuple(map(F,t)) if kind=='direct_pair' else (F(t),F(0)) for t in p['t']]
    if 'denominator' in method:
        assert gcd(10*prod(x.denominator for t in ts for x in t),N)==d
    elif 'singular' in method or 'discriminant' in method:
        ds=[]
        for t in ts:
            if gcd(prod(v.denominator for v in t),N)>1:ds.append(gcd(prod(v.denominator for v in t),N));continue
            v=mod(t,N);ds.append(gcd(knorm(ksub(kmul(v,v,N),(4,0),N),N),N))
        assert d in ds
    else:
        i=r.get('i',1);j=r.get('j',1)
        a,b=[tpower(mod(t,N),k*E,N) for t,k in zip(ts,(i,j))]
        assert gcd(knorm(ksub(a,b,N),N),N)==d
    return dict(residual=N,factor=d,cofactor=N//d,witness=r|{'ledger':None},source=p)
out={};factors=[]
for pre in ('triangle','double','raw_pair'):
    C=json.loads(Path(pre+'_catalogue.json').read_text());A=json.loads(Path(pre+'_results.json').read_text());assert len(A)==6
    rec=[]
    expected=Counter(rational_pair=len(C['pairs']),direct_pair=len(C.get('direct_pairs',[])))
    expected+=Counter()
    for x in A:
        r=x['result'];assert r['E_bits']==E.bit_length() and r['L']==1024
        l=r['ledger'];count=Counter(w['kind'] for w in l)
        if r['status']=='FACTOR':
            f=verify_factor(C,r);f.update(atlas=pre,parent=x['parent'],neighbor=x['neighbor']);factors.append(f)
        else:
            assert r['status']=='UNKNOWN' and count==expected
            assert all(w['status'] in ('NO_PROPER_FACTOR','IDENTICAL_LIFTED_TRACE','DEGENERATE') for w in l)
            assert all(w['complete_width']==1024 and w['covered']==1024**2 for w in l if w['status']=='NO_PROPER_FACTOR')
        for w in l:
            rel=next((v for v in relations if v['atlas']==pre and v['kind']==w['kind'] and v['id']==w['id']),None)
            if rel and w.get('status')=='NO_PROPER_FACTOR':
                assert w['aliases']>=rel['expected_aliases_at_L1024']
            if rel and rel['expected_identical_lift'] and w.get('status') is not None:assert w['status']=='IDENTICAL_LIFTED_TRACE'
        rec.append(dict(bits=x['residual'].bit_length(),status=r['status'],seconds=r['seconds'],
                        rectangle_coordinates=sum(w.get('covered',0) for w in l),aliases=sum(w.get('aliases',0) for w in l),
                        statuses=[(k,s,n) for (k,s),n in sorted(Counter((w['kind'],str(w.get('status'))) for w in l).items())]))
    out[pre]=rec
    print(pre,'statuses',Counter(r['status'] for r in rec),'logical rectangle coordinates',sum(r['rectangle_coordinates'] for r in rec),'full aliases',sum(r['aliases'] for r in rec))
Path('audit_mixed_results.json').write_text(json.dumps(out,indent=2))
Path('verified_factors.json').write_text(json.dumps(factors,indent=2))
print('independently verified proper factor witnesses',len(factors))

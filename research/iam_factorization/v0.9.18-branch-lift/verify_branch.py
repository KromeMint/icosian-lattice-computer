"""Independent companion-matrix trace, exact prime-field rank and witness audits."""
from fractions import Fraction as F
from math import gcd,isqrt,prod
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
R=json.loads(Path('../v0.9.17-mixed-orthogonal-chords/phase_relations.json').read_text())
def tr(r):return tuple(tuple(map(F,t)) if r['kind']=='direct_pair' else (F(t),F(0)) for t in r['traces'])
def mod(t,p):return tuple(x.numerator*pow(x.denominator,-1,p)%p for x in t)
def add(a,b,p):return ((a[0]+b[0])%p,(a[1]+b[1])%p)
def sub(a,b,p):return ((a[0]-b[0])%p,(a[1]-b[1])%p)
def mul(a,b,p):return ((a[0]*b[0]+a[1]*b[1])%p,(a[0]*b[1]+a[1]*b[0]+a[1]*b[1])%p)
def norm(a,p):return (a[0]*a[0]+a[0]*a[1]-a[1]*a[1])%p
@lru_cache(maxsize=256)
def trace_power(t,k,p):
    def times(A,B):return tuple(add(mul(A[2*i],B[j],p),mul(A[2*i+1],B[2+j],p),p) for i in range(2) for j in range(2))
    z=(0,0);o=(1,0);A=(t,(-1%p,0),o,z);B=(o,z,z,o)
    while k:
        if k&1:B=times(B,A)
        A=times(A,A);k>>=1
    return add(B[0],B[3],p)
@lru_cache(None)
def primes_of(n):
    q=2;fs=[]
    while q*q<=n:
        if n%q==0:
            fs.append(q)
            while n%q==0:n//=q
        q=3 if q==2 else q+2
    if n>1:fs.append(n)
    return tuple(fs)
def prime(p):return p>1 and all(p%d for d in range(2,isqrt(p)+1))
def check_rank(t,k,p):
    a=mod(t,p);assert trace_power(a,k,p)==(2%p,0)
    for q in primes_of(k):assert trace_power(a,k//q,p)!=(2%p,0)
def checks(a,b,p):
    vals={'t_minus_2':sub(a,(2,0),p),'t_plus_2':add(a,(2,0),p),
          'u_minus_2':sub(b,(2,0),p),'u_plus_2':add(b,(2,0),p),
          'difference':sub(a,b,p),'sum':add(a,b,p)}
    return {name:[gcd(norm(z,p),p),gcd(gcd(*z),p)] for name,z in vals.items()}
def verify_hit(N,h):
    if h.get('method')=='denominator':
        assert gcd(prod(v.denominator for a in tr(R[h['relation']]) for v in a)*10,N)==h['factor'];return
    t,u=tr(R[h['relation']]);k=E//h['exponent_divisor'];a,b=[trace_power(mod(x,N),k,N) for x in (t,u)]
    assert checks(a,b,N)[h['expression']][0 if h['gcd_kind']=='norm' else 1]==h['factor']

a=json.loads(Path('rank_branch_audit.json').read_text());ranks=0
for x in a:
    t,u=tr(R[x['relation']]);m,n,s=(R[x['relation']][k] for k in ('m','n','sign'))
    for w in x['rows']:
        p=w['p'];assert prime(p)
        c,d=w['rank_t'],w['rank_u'];check_rank(t,c,p);check_rank(u,d,p);ranks+=2
        g=1 if s==1 else 2;assert c//gcd(c,g*m)==d//gcd(d,g*n)
print('independent exact ranks verified',ranks,flush=True)
b=json.loads(Path('branch_lift_results.json').read_text());assert len(b)==6
for x in b:
    r=x['result'];assert r['status']=='UNKNOWN'
    assert len(r['seeds'])==231 and len(r['ledger'])==44
    assert Counter(w['status'] for w in r['ledger'])=={'NO_PROPER_FACTOR':41,'IDENTICAL_LIFTED_TRACE':3}
    assert all(w['complete_width']==1024 and w['covered']==1024**2 for w in r['ledger'] if w['status']=='NO_PROPER_FACTOR')
    assert all(d in (1,x['residual']) for w in r['seeds'] for ds in w['checks'].values() for d in ds)
print('all six residual ledgers verified complete, logical rectangle coords',sum(w['covered'] for x in b for w in x['result']['ledger']),flush=True)
a=json.loads(Path('branch_replay_results.json').read_text());assert len(a)==83;verified=0
for x in a:
    for k in ('full','branch'):
        hs=x[k+'_hits'];assert x[k+'_recovered']==bool(hs)
        for h in hs:assert 1<h['factor']<x['N'] and x['N']%h['factor']==0
        if hs:verify_hit(x['N'],hs[0]);verified+=1
print('positive classification independent representative witnesses verified',verified,flush=True)
x=next(x for x in a if x['branch_recovered'] and not x['full_recovered'])
N=x['N'];h=x['branch_hits'][0];verify_hit(N,h)
for r in R:
    t,u=tr(r);v,w=[trace_power(mod(z,N),E,N) for z in (t,u)]
    assert all(d in (1,N) for ds in checks(v,w,N).values() for d in ds)
out=dict(id=x['id'],N=N,factor=h['factor'],cofactor=N//h['factor'],witness=h,source=R[h['relation']],
         full_control_independently_checked=True,factor_trial_prime=prime(h['factor']),cofactor_trial_prime=prime(N//h['factor']))
assert out['factor_trial_prime'] and out['cofactor_trial_prime']
Path('branch_only_witness.json').write_text(json.dumps(out,indent=2))
print('branch-only independent witness',out,flush=True)

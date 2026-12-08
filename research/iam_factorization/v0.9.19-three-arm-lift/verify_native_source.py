"""Verify native finite transporter and its exact cubic model; audit completed ledgers."""
import json
from triangle_closure import V,qsub,qmul,conj,sumsq,trace
from three_arm_lift import raw_states
from cubic_audit import cubic_states,mod,TR
from prime_kernel import primes_through
from twin_fold import ONE
src=json.load(open('../v0.9.17-mixed-orthogonal-chords/raw_pair_catalogue.json'))['direct_pairs'][199]
assert src['source']['anchor']==119 and src['source']['target']==75 and src['source']['orthogonal_origin']==45
a,r,u=[V[i] for i in (119,75,45)]
e=qsub(u,a);f=qsub(r,u);d=qsub(r,a)
A=qmul(d,conj(e));C=qmul(e,conj(f));B=qmul(d,conj(f));D=sumsq(C[1:])
assert qmul(A,C)==qmul(qmul(e,conj(e)),B)
assert A[1:]==conj(C)[1:] and B[1:]==C[1:]
ts=[trace(x[0],D) for x in (A,C,B)]
assert ts[:2]==list(TR[:2]) and ts[2]==(-1,0)
w=dict(s=[A[0],C[0],B[0]],D=D,t=[[str(y) for y in t] for t in ts])
ledger=json.load(open('three_arm_results.json'))
ns=[p for p in primes_through(4096) if p>5]+[x['residual'] for x in ledger]
for n in ns:
    R,raw,ds,g=raw_states(n,w);a,c,b=g
    assert R.power(b,3)==ONE and b!=ONE
    assert R.mul(a,R.conj(b))==R.conj(c)
    assert R.ka(R.mul(a,b)[:2],R.mul(a,b)[:2])==mod(TR[2],n)
    S,z,omega,X=cubic_states(n);gamma=(0,0,4*a[2]%n,4*a[3]%n)
    def hom(x):return R.ka(x[:2],R.km(x[2:],gamma[:2]))+R.km(x[2:],gamma[2:])
    assert R.mul(gamma,gamma)==((-15)%n,0,0,0)
    assert hom(z)==a and hom(omega)==R.conj(b) and hom(X[2])==R.mul(a,b)
print('Native transporter and cubic map verified:',len(ns),'moduli.')
assert len(ledger)==6
for x in ledger:
    r=x['result'];n=x['residual']
    assert r['N']==n and r['status']=='UNKNOWN'
    assert len(r['stages'])==34*104 and len(r['cubic'])==104 and len(r['folds'])==77
    assert all(d in (1,n) for s in r['stages'] for ds in s['checks'].values() for d in ds)
    for s in r['cubic']:
        assert s['tag_distinct']==3 and s['power_distinct']==(1 if s['k_mod3']==0 else 3)
        assert all(d in (1,n) for k in ('power_checks','tag_checks') for ds in s[k].values() for d in ds)
    assert all(f['status']=='NO_PROPER_FACTOR' and f['covered']==2*1024**2 for f in r['folds'])
cyc=json.load(open('cyclic_fold_results.json'))
assert {x['residual'] for x in cyc}=={x['residual'] for x in ledger}
for x in cyc:
    assert x['result']['status']=='UNKNOWN' and len(x['result']['rows'])==3
    assert all(row['states']==9214 and row['logical_coordinates']==6291456 for row in x['result']['rows'])
print('Completed result ledgers verified: 6 residuals, 21216 triangle stages, 624 cubic stages, 462 folds.')

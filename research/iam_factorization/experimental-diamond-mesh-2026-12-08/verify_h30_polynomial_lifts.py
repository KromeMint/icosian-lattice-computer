#!/usr/bin/env python3
"""Independent affine replay of squared and shifted closure ticks.
Every accepted factor is an exact divisor. Recover the actual residual order
from the annihilating tick only after factor search; no order oracle is used.
"""
import json,sys
from pathlib import Path
from collections import Counter
from math import gcd,prod
from sympy import factorint,primerange,isprime
from verify_h30_projective_closure import Mont,fields,verify

def verify_power(r):
 N=int(r['N']);p,q=map(int,r['postcheck']);assert p*q==N and p!=q and isprime(p) and isprime(q)
 if r['status']!='FACTOR':return None
 w=r['data'];pw=int(w.get('power',1));sh=int(w.get('shift',0));assert pw in (1,2) and sh in (0,1)
 d=int(r['factor']);assert d in (p,q);a,b,norm=map(lambda k:int(w[k]),('a','b','norm'));golden=int(w['golden']);assert norm==(a*a+a*b-b*b)%N if golden else norm==a%N
 assert d in (gcd(norm,N),gcd(a,N),gcd(b,N));stage=w['stage'];D=int(w.get('D',30));hits=[]
 if stage=='stage2':
  m,j,pl,pr=map(lambda k:int(w[k]),('m','j','pl','pr'));assert D%30==0 and 0<j<D//2 and gcd(j,D)==1 and min(j%30,30-j%30) in (1,7,11,13)
  assert pl or pr
  for v,zz in ((pl,D*m-j),(pr,D*m+j)):
   if v:assert v==zz and r['B1']<v<=r['B2'] and isprime(v)
  u=(D*m)**pw+(sh if pw==2 else 0);v=j**pw+(sh if pw==2 else 0)
 for F in fields(d,golden):
  if F.a(a%d,F.k(F.phi,b)):continue
  if stage=='setup':hits.append(dict(kind='setup',root=F.root));continue
  E=Mont(F,int(w['sigma_a']),int(w['sigma_b']));Q=E.P
  for ell in primerange(2,r['B1']+1):
   if stage=='stage1' and ell>int(w['pl']):break
   k=int(ell)
   while k<=r['B1']//ell:k*=int(ell)
   Q=E.mul(k,Q)
  if stage=='stage1':hits.append(dict(kind='stage1' if Q is None else 'degenerate',root=F.root));continue
  if stage=='step':hits.append(dict(kind='step' if E.mul(D,Q) is None else 'degenerate',root=F.root));continue
  if Q is None:hits.append(dict(kind='degenerate',root=F.root));continue
  U,V=E.mul(u,Q),E.mul(v,Q);ks=[k for k in (u-v,u+v) if E.mul(k,Q) is None]
  if not ks:hits.append(dict(kind='degenerate',root=F.root));continue
  assert E.on(U) and E.on(V) and (U is None and V is None or U is not None and V is not None and U[0]==V[0])
  m0=ks[0];fs=factorint(m0);assert prod(k**e for k,e in fs.items())==m0 and all(isprime(k) for k in fs)
  for k in fs:
   while m0%k==0 and E.mul(m0//k,Q) is None:m0//=k
  assert m0>1 and E.mul(m0,Q) is None and all(E.mul(m0//k,Q) is not None for k in fs if m0%k==0)
  fs={int(k):int(e) for k,e in factorint(m0).items()};hits.append(dict(kind='polynomial' if pw==2 else 'stage2',root=F.root,closures=ks,residual_order=m0,residual_factors=fs,beyond_bound=any(k>r['B2'] for k in fs)))
 assert hits
 return dict(bits=r['bits'],small=r['small'],index=r['index'],mode=r['mode'],engine=r['engine'],factor=str(d),stage=stage,arms=hits)

if __name__=='__main__':
 for name in sys.argv[1:]:
  stats=Counter()
  for l in Path(name).read_text().splitlines():
   r=json.loads(l);z=verify_power(r);stats[r['status']]+=1
   if z:
    z['engine']=r['engine'];stats['phase_verified']+=any(h['kind'] not in ('degenerate','setup') for h in z['arms']);stats['degenerate_only']+=all(h['kind']=='degenerate' for h in z['arms']);stats['beyond_bound']+=any(h.get('beyond_bound') for h in z['arms']);print(json.dumps(z),flush=True)
  print('PASS',Path(name).name,dict(stats),flush=True)

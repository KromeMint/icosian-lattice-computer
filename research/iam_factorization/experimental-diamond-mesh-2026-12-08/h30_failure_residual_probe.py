#!/usr/bin/env python3
"""Post-run diagnosis only: use previously recorded fixture factors to
independently check whether first-curve residual order is <= stage-two cap.
Nothing here is input to the blind factoring engine.
"""
from math import isqrt
from pathlib import Path
from time import perf_counter
import json,sys
from sympy import primerange,factorint
from verify_h30_projective_closure import Mont,fields

# Exact bounded order search: any k in [1,B] can be written i*m-j with
# 0<=j<m and 1<=i<=ceil(B/m). First test baby repeats, then all giants.
def bounded_order(E,Q,B):
 if Q is None:return 1,0,0
 m=isqrt(B)+1;tab={};R=None
 for j in range(m):
  if R in tab:
   n=j-tab[R];assert E.mul(n,Q) is None;return n,len(tab),0
  tab[R]=j;R=E.add(R,Q)
 S=R
 for i in range(1,(B+m-1)//m+1):
  j=tab.get(S)
  if j is not None:
   n=i*m-j
   if 1<=n<=B:
    assert E.mul(n,Q) is None
    for p in factorint(n):
     while n%p==0 and E.mul(n//p,Q) is None:n//=p
    return n,len(tab),i
  S=E.add(S,R)
 return None,len(tab),(B+m-1)//m

if __name__=='__main__':
 if '--replay' in sys.argv:
  from verify_h30_euclidean_primes import prime
  for l in (Path(__file__).resolve().parent/'h30_failure_residual_probe.jsonl').read_text().splitlines():
   r=json.loads(l);p=int(r['prime']);assert prime(p) and int(r['N'])%p==0
   F=fields(p,False)[0];E=Mont(F,r['sigma'],0);Q=E.P
   for ell in primerange(2,r['stage1_bound']+1):
    k=int(ell)
    while k<=r['stage1_bound']//ell:k*=int(ell)
    Q=E.mul(k,Q)
   n,b,g=bounded_order(E,Q,r['residual_bound']);assert n==r['residual_order'] and b==r['babies'] and g==r['giants']
   print('PASS residual bounded-order proof',p,r['residual_bound'],n,flush=True)
  sys.exit(0)
 from random import Random
 # Read actual sigma emitted by a portable first-curve probe; C++ RNG is
 # not reconstructed using Python's different RNG implementation.
 import subprocess
 P=Path(__file__).resolve().parent/'prime_relation'
 rows=[json.loads(l) for l in (P/'h30_euclidean_hard.jsonl').read_text().splitlines()]
 for r in rows:
  if r['status']!='TIMEOUT' or (r['bits'],r['index']) not in ((208,0),(256,0)):continue
  for p in map(int,r['postcheck']):
   t=perf_counter();z=subprocess.check_output([str(P/'h30_golden_probe'),str(p),str(r['B1']),str(r['B1']), '1',str(r['seed']),r['mode']],text=True).split();assert z[0]=='PROBE';w=dict(zip(z[1::2],z[2::2]));sa,sb=int(w['sigma_a']),int(w['sigma_b']);F=fields(p,False)[0];E=Mont(F,sa,sb);Q=E.P
   for ell in primerange(2,r['B1']+1):
    k=int(ell)
    while k<=r['B1']//ell:k*=int(ell)
    Q=E.mul(k,Q)
   X,Z=int(w['X']),int(w['Z']);assert Q is not None and Z and X%p==Q[0]*Z%p
   n,b,g=bounded_order(E,Q,r['B2']);print(json.dumps(dict(N=r['N'],bits=r['bits'],prime=str(p),curve=0,sigma=sa,stage1_bound=r['B1'],residual_bound=r['B2'],residual_order=n,proved_no_return=n is None,babies=b,giants=g,wall=perf_counter()-t)),flush=True)

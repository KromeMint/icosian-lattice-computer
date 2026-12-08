#!/usr/bin/env python3
"""Count the recovered prime field using 30 fixed Fibonacci route points.
No table of visited points. No known group order passed to the guide.
Candidate count independently proven by exact seed order and Hasse interval.
"""
from math import isqrt,prod
from random import Random
from time import perf_counter
from pathlib import Path
from sympy import factorint,isprime
import json,sys
from iam_h30_recovered_field_count_2026_12_08 import setup
from iam_bounded_prime_phase_inverse_2026_12_08 import fibonacci_steps
from iam_large_prime_field_stress_2026_12_08 import jacobian_mul

def inverse(E,G,H,hi,rng):
 if H is None:return 0,0,0
 work=0
 for a in range(1,9):
  sizes=fibonacci_steps(isqrt(hi)+1,rng);routes=[E.mul(s,G) for s in sizes];avg=max(1,sum(sizes)//len(sizes));tame=max(64,(3*hi+avg-1)//avg)
  def hop(P):
   k=0 if P is None else (P[0]^(P[1]<<1))%30
   return E.add(P,routes[k]),sizes[k]
  T=E.mul(hi,G);td=0
  for _ in range(tame):T,k=hop(T);td+=k
  assert T==E.mul(hi+td,G);work+=tame
  W=H;wd=0
  while wd<=hi+td:
   if W==T:
    j=hi+td-wd
    if 0<=j<=hi and E.mul(j,G)==H:return j,work,a
    break
   W,k=hop(W);wd+=k;work+=1
 return None,work,8

def count(r):
 p,ell,E,P,root=setup(r);h=isqrt(4*p);L=p+1-h;U=p+1+h;lo=(L+ell-1)//ell;hi=U//ell;G=E.mul(ell,P);H=E.neg(E.mul(lo,G));t=perf_counter()
 j,work,a=inverse(E,G,H,hi-lo,Random(90961208+p));n=None if j is None else (lo+j)*ell;search=perf_counter()-t
 if n is None:return dict(p=p,ell=ell,status='UNKNOWN',steps=work,attempts=a,search=search,retained=30)
 assert E.mul(n,P) is None and jacobian_mul(E,n,P) is None and L<=n<=U
 fs=factorint(n);assert prod(k**e for k,e in fs.items())==n and all(isprime(k) for k in fs)
 m=n
 for k in fs:
  while m%k==0 and E.mul(m//k,P) is None:m//=k
 assert jacobian_mul(E,m,P) is None and all(jacobian_mul(E,m//k,P) is not None for k in fs if m%k==0)
 assert (L+m-1)//m==U//m==n//m
 return dict(p=p,ell=ell,count=n,seed_order=m,status='EXACT',steps=work,attempts=a,search=search,wall=perf_counter()-t,retained=30,interval=hi-lo+1)

if __name__=='__main__':
 for name in sys.argv[1:]:
  for l in Path(name).read_text().splitlines():
   r=json.loads(l)
   if r['status']=='FACTOR' and r['bits']>=160 and r['small']==r['bits']//2 and r['data']['stage']=='stage2' and (r['bits']>160 or r['index']==0):print(json.dumps(count(r)),flush=True)

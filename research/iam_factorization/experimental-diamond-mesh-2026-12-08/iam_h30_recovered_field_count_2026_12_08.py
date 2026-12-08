#!/usr/bin/env python3
"""A closure on an unknown factor becomes a known order divisor after gcd.
Use that divisor to narrow a field's exact point-count interval; not an
independent pre-factor oracle. Independent affine and projective checks.
"""
from math import isqrt,prod,lcm
from time import perf_counter
from pathlib import Path
from random import Random
import json,sys
from sympy import factorint,primerange,isprime
from verify_h30_projective_closure import Mont,fields,verify
from iam_large_prime_field_stress_2026_12_08 import GeneralCurve,jacobian_mul,nonsquare,random_point

def setup(r):
 d=int(r['factor']);w=r['data'];hits=verify(r)['arms'];h=next(h for h in hits if h.get('prime_closures') and h['root'] is not None)
 ell=h['prime_closures'][0];f=next(f for f in fields(d,int(w['golden'])) if f.root==h['root']);E=Mont(f,int(w['sigma_a']),int(w['sigma_b']))
 # x'=B*x+AB/3, y'=B^2*y. All unit operations occur in the known field.
 A=f.m(E.A,E.B);B=f.m(E.B,E.B);z=f.div(A,3);a=f.s(B,f.m(A,z));b=f.s(f.k(f.pow(z,3),2),f.m(B,z));C=GeneralCurve(f,a,b);P=(f.a(f.m(E.B,E.P[0]),z),B);assert C.on(P)
 return d,ell,C,P,h['root']

def count(r):
 t=perf_counter();p,ell,E,P,root=setup(r);f=E.F;assert f.q==p
 h=isqrt(4*p);L=p+1-h;U=p+1+h;lo=(L+ell-1)//ell;hi=U//ell;w=hi-lo+1;m=isqrt(w-1)+1
 # By the witnessed nonzero ell-primary residual, ell divides group cardinality.
 R=E.mul(ell,P);assert R is not None
 table={};Q=None
 for j in range(m):table.setdefault(Q,j);Q=E.add(Q,R)
 jump=E.neg(Q);T=E.neg(E.mul(lo,R));n=None
 for i in range((w+m-1)//m):
  j=table.get(T)
  if j is not None and lo+i*m+j<=hi:n=(lo+i*m+j)*ell;break
  T=E.add(T,jump)
 if n is None:raise RuntimeError('unresolved point count')
 assert L<=n<=U and E.mul(n,P) is None
 def exact_cert(C,Q,n):
  assert C.on(Q) and C.mul(n,Q) is None and jacobian_mul(C,n,Q) is None
  factors={int(k):int(v) for k,v in factorint(n).items()};assert n==prod(k**e for k,e in factors.items()) and all(isprime(k) for k in factors)
  order=n
  for k in factors:
   while order%k==0 and C.mul(order//k,Q) is None:order//=k
  fs={k:0 for k in factors if order%k==0}
  for k in fs:
   x=order
   while x%k==0:fs[k]+=1;x//=k
  assert order==prod(k**v for k,v in fs.items()) and jacobian_mul(C,order,Q) is None and all(jacobian_mul(C,order//k,Q) is not None for k in fs)
  return dict(point=Q,order=order,factorization=fs)
 cert=exact_cert(E,P,n);assert cert['order']%ell==0 and (L+cert['order']-1)//cert['order']==U//cert['order']==n//cert['order']
 rng=Random(60712826+p);z=nonsquare(f,rng);E2=GeneralCurve(f,f.m(E.A,f.pow(z,2)),f.m(E.B,f.pow(z,3)));n2=2*(p+1)-n;assert L<=n2<=U
 ts=[];M=1
 for _ in range(8):
  Q=random_point(E2,rng,z);c=exact_cert(E2,Q,n2);ts.append(c);M=lcm(M,c['order'])
  if (L+M-1)//M==U//M==n2//M:break
 else:raise RuntimeError('twist order ambiguous')
 return dict(N=r['N'],bits=r['bits'],p=p,root=root,prime_residual=ell,coefficients=[E.A,E.B],count=n,seed_certificate=cert,twist_non_square=z,twist_count=n2,twist_certificates=ts,original_interval_width=U-L+1,narrowed_interval_width=w,table_entries=len(table),giant_steps=i+1,wall=perf_counter()-t)

if __name__=='__main__':
 for name in sys.argv[1:]:
  for line in Path(name).read_text().splitlines():
   r=json.loads(line)
   if r['status']=='FACTOR' and r['bits']>=160 and r['small']==r['bits']//2 and r['data']['stage']=='stage2' and (r['bits']>160 or r['index']==0):
    print(json.dumps(count(r)),flush=True)

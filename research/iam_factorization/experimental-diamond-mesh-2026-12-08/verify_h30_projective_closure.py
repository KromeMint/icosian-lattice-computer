#!/usr/bin/env python3
"""Independent affine replay of composite-ring projective closure evidence.
No factor search here. Fixture factors used only after blind search completion.
"""
from pathlib import Path
from math import gcd
from random import Random
from collections import Counter
import json,sys
from sympy import primerange,sqrt_mod,isprime
from iam_prime_field_curve_probe_2026_12_08 import GF

class Mont:
 def __init__(self,F,sa,sb):
  self.f=F;f=F;self.sig=f.a(sa%f.p,f.k(f.phi,sb));u=f.s(f.m(self.sig,self.sig),5%f.p);v=f.k(self.sig,4)
  U=f.pow(u,3);V=f.pow(v,3);A=f.m(f.pow(f.s(v,u),3),f.a(f.k(u,3),v));C=f.k(f.m(U,v),16)
  self.A24=A;self.C24=C;self.A=f.s(f.k(f.div(A,C),4),2);x=f.div(U,V);self.B=f.m(x,f.sum((f.m(x,x),f.m(self.A,x),1)));self.P=(x,1)
  assert self.B and f.s(f.m(self.A,self.A),4%f.p) and self.on(self.P)
 def on(self,P):
  if P is None:return True
  x,y=P;f=self.f;return f.m(self.B,f.m(y,y))==f.m(x,f.sum((f.m(x,x),f.m(self.A,x),1)))
 def add(self,P,Q):
  if P is None:return Q
  if Q is None:return P
  x,y=P;u,v=Q;f=self.f
  if x==u:
   if f.a(y,v)==0:return None
   assert y==v
   slope=f.div(f.sum((f.k(f.m(x,x),3),f.k(f.m(self.A,x),2),1)),f.k(f.m(self.B,y),2))
  else:slope=f.div(f.s(v,y),f.s(u,x))
  X=f.s(f.m(self.B,f.m(slope,slope)),f.sum((self.A,x,u)))
  return X,f.s(f.m(slope,f.s(x,X)),y)
 def mul(self,k,P):
  Q=None
  for c in bin(k)[2:]:
   Q=self.add(Q,Q)
   if c=='1':Q=self.add(Q,P)
  return Q
 def xz(self,P):return (1,0) if P is None else (P[0],1)
 def dbl(self,P):
  f=self.f;X,Z=P;a=f.pow(f.a(X,Z),2);b=f.pow(f.s(X,Z),2);e=f.s(a,b)
  return f.m(self.C24,f.m(a,b)),f.m(e,f.a(f.m(self.C24,b),f.m(self.A24,e)))
 def diffadd(self,P,Q,D):
  f=self.f;X,Z=P;Y,W=Q;U,V=D;a=f.m(f.s(X,Z),f.a(Y,W));b=f.m(f.a(X,Z),f.s(Y,W))
  return f.m(V,f.pow(f.a(a,b),2)),f.m(U,f.pow(f.s(a,b),2))
 def match(self,Q,P):
  f=self.f;X,Z=Q;u,v=self.xz(P);return (X or Z) and f.m(X,v)==f.m(u,Z)
 def ladder(self,k,P):
  a=P;b=self.dbl(P)
  for i in bin(k)[3:]:
   if i=='1':a,b=self.diffadd(a,b,P),self.dbl(b)
   else:a,b=self.dbl(a),self.diffadd(a,b,P)
  return a

def fields(p,golden):
 if not golden:return [GF(p,0)]
 roots=sqrt_mod(5,p,all_roots=True)
 return [GF(p,(1+int(r))*pow(2,-1,p)%p) for r in roots] or [GF(p)]

def test_projective():
 rng=Random(90812026);count=Counter()
 for p in (31,59,101,103,109,127,191,223,257,1009):
  for golden in (False,True):
   for f in fields(p,golden):
    for _ in range(8):
     try:E=Mont(f,rng.randrange(6,10000),rng.randrange(1,10000) if golden else 0)
     except (AssertionError,ValueError):continue
     P=E.P
     for k in (1,2,3,4,5,7,11,13,30,31,101):
      A=E.mul(k,P);Q=E.ladder(k,E.xz(P));assert E.on(A)
      # Exceptional differential formulas (0:0) must be detected as nonunits;
      # they are not projective points; do not claim valid curve coordinates.
      if Q==(0,0):count['degenerate']+=1;continue
      assert E.match(Q,A),(p,k,Q,A);count['ladder']+=1
     for _ in range(5):
      a,b=rng.randrange(1,40),rng.randrange(1,40);U,V=E.mul(a,P),E.mul(b,P)
      D=E.mul(abs(a-b),P);R=E.diffadd(E.xz(U),E.xz(V),E.xz(D))
      if R==(0,0):count['degenerate']+=1;continue
      assert E.match(R,E.add(U,V));count['diffadd']+=1
 return count

def verify(row):
 N=int(row['N']);p,q=map(int,row['postcheck']);assert p*q==N and p!=q and isprime(p) and isprime(q)
 if row['status']!='FACTOR':return None
 d=int(row['factor']);assert d in (p,q);w=row['data'];a,b,norm=map(lambda k:int(w[k]),('a','b','norm'));golden=int(w['golden']);assert norm==(a*a+a*b-b*b)%N if golden else norm==a%N
 assert d in (gcd(norm,N),gcd(a,N),gcd(b,N));stage=w['stage'];sa,sb=int(w['sigma_a']),int(w['sigma_b']);hits=[]
 for f in fields(d,golden):
  v=f.a(a%d,f.k(f.phi,b))
  if v:continue
  if stage=='setup':hits.append({'kind':'setup'});continue
  E=Mont(f,sa,sb);P=E.P
  for ell in primerange(2,row['B1']+1):
   if stage=='stage1' and ell>int(w['pl']):break
   k=int(ell)
   while k<=row['B1']//ell:k*=int(ell)
   P=E.mul(k,P)
  if stage=='stage1':assert P is None;hits.append({'kind':'stage1','root':f.root})
  elif stage=='step':assert E.mul(int(w.get('D',30)),P) is None;hits.append({'kind':'step','root':f.root})
  elif stage=='stage2':
   assert P is not None
   m,j,pl,pr=map(lambda k:int(w[k]),('m','j','pl','pr'));D=int(w.get('D',30));assert D%30==0 and 0<j<D//2 and gcd(j,D)==1 and min(j%30,30-j%30) in (1,7,11,13)
   assert pl or pr
   for v,zz in ((pl,D*m-j),(pr,D*m+j)):
    if v:assert v==zz and row['B1']<v<=row['B2'] and isprime(v)
   U,V=E.mul(D*m,P),E.mul(j,P)
   ks=[k for k in (D*m-j,D*m+j) if E.mul(k,P) is None]
   if ks:assert E.on(U) and E.on(V) and (U is None and V is None or U is not None and V is not None and U[0]==V[0])
   # A cross determinant can also vanish due to an undefined projective
   # coordinate. In that case the gcd still certifies a factor but not phase.
   hits.append({'kind':'stage2' if ks else 'degenerate','root':f.root,'closures':ks,'prime_closures':[k for k in ks if k in (pl,pr)]})
  else:raise AssertionError(stage)
 assert hits,('no vanishing arm',row)
 return dict(bits=row['bits'],small=row['small'],index=row['index'],mode=row['mode'],factor=str(d),stage=stage,arms=hits)

if __name__=='__main__':
 print('PASS projective versus affine',dict(test_projective()),flush=True)
 stats=Counter()
 for name in sys.argv[1:]:
  for line in Path(name).read_text().splitlines():
   row=json.loads(line);r=verify(row);stats[row['status']]+=1
   if r:print(json.dumps(r),flush=True);stats['phase_verified']+=any(h['kind']!='degenerate' for h in r['arms'])
 print('PASS independent exact product, gcd and affine replay',dict(stats),flush=True)

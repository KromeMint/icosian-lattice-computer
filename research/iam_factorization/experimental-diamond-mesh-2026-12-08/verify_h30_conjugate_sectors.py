#!/usr/bin/env python3
"""Exact affine audit of rational-coefficient golden conjugate sectors.
Prime factors are provided only for post-search replay, not for search.
"""
from collections import Counter
from random import Random
from math import gcd,lcm
from pathlib import Path
from sympy import primerange,sqrt_mod,factorint,isprime
from verify_h30_projective_closure import Mont,fields
from iam_prime_field_curve_probe_2026_12_08 import GF,chi
import json,sys

def curve(f,A,B):
 E=Mont.__new__(Mont);E.f=f;E.A=A%f.p;E.B=B%f.p
 assert E.B and (E.A*E.A-4)%f.p
 return E
def neg(f,P):return None if P is None else (P[0],f.n(P[1]))
def setup(p,a,b,c,d):
 a,b,c,d=(v%p for v in (a,b,c,d))
 x0,x1=a*a+5*b*b,2*a*b;y0,y1=c*c+5*d*d,2*c*d
 f0,f1=a*x0+5*b*x1+a,b*x0+a*x1+b
 det=(x0*y1-y0*x1)%p
 if not b or not det:return None
 A=(y0*f1-y1*f0)*pow(det,-1,p)%p;B=(x0*f1-x1*f0)*pow(det,-1,p)%p
 if not B or not (A*A-4)%p:return None
 t=d*pow(b,-1,p)%p;u=c*pow(5*b,-1,p)%p
 xp=(B*t*t-A-2*a)%p;yp=(t*(a-xp)-c)%p
 xm=(5*B*u*u-A-2*a)%p;ym=(u*(a-xm)-d)%p
 return A,B,(xp,yp),(xm,ym)
def count(p,A,B):
 return p+1+sum(chi(p,B*x*(x*x+A*x+1)) for x in range(p))
def order(E,P,C):
 assert E.on(P) and E.mul(C,P) is None
 n=C
 for ell in factorint(C):
  while n%ell==0 and E.mul(n//ell,P) is None:n//=ell
 assert E.mul(n,P) is None and all(E.mul(n//ell,P) is not None for ell in factorint(n))
 return n
def verify_torsion():
 stats=Counter()
 for p in list(primerange(31,1000))[::4]:
  for sigma in range(6,30):
   f=GF(p,0)
   try:E=Mont(f,sigma,0)
   except (ValueError,AssertionError):continue
   t=(sigma*sigma-5)*pow(4*sigma,-1,p)%p;h=(sigma*sigma+5)*pow(2*sigma,-1,p)%p
   assert h*h%p==(4*t*t+5)%p and h and t
   T=(t,pow(t*t*h,-1,p));assert E.on(T) and E.mul(3,T) is None
   assert count(p,E.A,E.B)%12==0;stats['rational_order_multiple_of_12']+=1
 print('PASS prior rational family 3-torsion certificate and exact point count',dict(stats))
 return stats

def verify_geometry():
 rng=Random(891006);stats=Counter();examples={}
 for p in list(primerange(31,1000))[::4]:
  for _ in range(24):
   a,b,c,d=[rng.randrange(p) for _ in range(4)];s=setup(p,a,b,c,d)
   if s is None:stats['rejected']+=1;continue
   A,B,Pp,Pm=s;inert=chi(p,5)==-1;kind='inert' if inert else 'split'
   ep=curve(GF(p,0),A,B);em=curve(GF(p,0),A,5*B)
   Cp,Cm=count(p,A,B),count(p,A,5*B)
   assert (Cp+Cm==2*(p+1)) if inert else (Cp==Cm)
   rp,rm=order(ep,Pp,Cp),order(em,Pm,Cm)
   for f in fields(p,True):
    alpha=f.s(f.k(f.phi,2),1);assert f.m(alpha,alpha)==5
    E=curve(f,A,B)
    P=(f.a(a,f.k(alpha,b)),f.a(c,f.k(alpha,d)))
    S=(f.s(a,f.k(alpha,b)),f.s(c,f.k(alpha,d)))
    U=Pp;V=(Pm[0],f.k(alpha,Pm[1]))
    assert all(E.on(T) for T in (P,S,U,V))
    assert E.add(P,S)==U and E.add(P,neg(f,S))==V
    assert E.add(U,V)==E.mul(2,P) and E.add(U,neg(f,V))==E.mul(2,S)
    if inert:
     assert tuple(map(f.conj,U))==U and tuple(map(f.conj,V))==neg(f,V)
     r=order(E,P,Cp*Cm);L=lcm(rp,rm)
     assert r%L==0 and 2*L%r==0
    stats['embedding_replays']+=1
   stats[kind]+=1
   stats[kind+'_distinct_orders']+=rp!=rm
   stats[kind+'_minus_new_odd_prime']+=bool((set(factorint(rm))-{2})-set(factorint(rp)))
   if kind not in examples and rp!=rm:examples[kind]=dict(p=p,A=A,B=B,plus=Pp,minus=Pm,Cplus=Cp,Cminus=Cm,rplus=rp,rminus=rm)
 print('PASS independent affine reconstruction, parity, point counts, exact orders',dict(stats))
 print('examples',json.dumps(examples))
 return stats

def replay(row):
 N=int(row['N']);p,q=map(int,row['postcheck']);assert N==p*q and isprime(p) and isprime(q)
 if row['status']!='FACTOR':return None
 d=int(row['factor']);w=row['data'];assert d in (p,q) and gcd(int(w['witness']),N)==d
 stage=w['stage'];sector=w['sector']
 if stage in ('setup','seed_x'):return 'factor_only_'+stage
 for t in (p,q):
  A,B=int(w['A']),int(w['B']);f=GF(t,0)
  if sector=='suyama':
   E=Mont(f,int(w['sigma']),0);P=E.P;assert E.A==A%t and P[0]==int(w['xp'])%t
  else:
   s=setup(t,*[int(w[k]) for k in 'abcd']);assert s is not None
   aa,bb,pp,pm=s;assert aa==A%t and bb==B%t
   assert pp==tuple(int(w[k])%t for k in ('xp','yp')) and pm==tuple(int(w[k])%t for k in ('xm','ym'))
   E=curve(f,A,B if sector=='plus' else 5*B);P=pp if sector=='plus' else pm
   assert E.on(P)
  for ell in primerange(2,row['B1']+1):
   if stage=='stage1' and ell>int(w['pl']):break
   k=int(ell)
   while k<=row['B1']//ell:k*=int(ell)
   P=E.mul(k,P)
  if stage=='stage1':hit=P is None
  elif stage=='step':hit=E.mul(210,P) is None
  elif stage=='stage2':
   m,j,pl,pr=map(lambda k:int(w[k]),('m','j','pl','pr'))
   assert 0<j<105 and gcd(j,210)==1 and (pl or pr)
   for ell,k in ((pl,210*m-j),(pr,210*m+j)):
    if ell:assert ell==k and row['B1']<ell<=row['B2'] and isprime(ell)
   hit=P is not None and any(E.mul(k,P) is None for k in (210*m-j,210*m+j))
  else:raise ValueError(stage)
  if t==d:kind=stage if hit else 'factor_only_undefined'
 return kind
if __name__=='__main__':
 verify_geometry()
 verify_torsion()
 for name in sys.argv[1:]:
  stats=Counter()
  for line in Path(name).read_text().splitlines():
   row=json.loads(line);kind=replay(row);stats[(row['mode'],kind or row['status'])]+=1
   if kind:print('replay',row['bits'],row['index'],row['mode'],row['data']['sector'],kind,row['factor'])
  print('PASS independent witness replay',dict(stats))

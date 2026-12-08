#!/usr/bin/env python3
"""Exact pair replay of the sign-invariant golden conic closure."""
from math import gcd
from pathlib import Path
from random import Random
from sympy import primerange,isprime
from collections import Counter
import json,sys

def prod(x,y,n):
 a,b=x;c,d=y;return ((a*c+b*d)%n,(a*d+b*c+b*d)%n)
def pw(x,k,n):
 y=(1,0)
 while k:
  if k&1:y=prod(y,x,n)
  x=prod(x,x,n);k//=2
 return y
def trace(x,n):return (2*x[0]+x[1])%n
def norm(x,n):a,b=x;return (a*a+a*b-b*b)%n

def trace_pow(t,k,n):
 a,b=2%n,t
 for c in bin(k)[2:]:
  z=(a*b-t)%n
  if c=='1':a,b=z,(b*b-2)%n
  else:a,b=(a*a-2)%n,z
 return a
rng=Random(121208)
for _ in range(512):
 n=rng.randrange(5,1<<rng.randrange(8,256))|1;k=rng.randrange(1<<64);g=pw((1,1),rng.randrange(1<<32),n);assert norm(g,n)==1
 assert trace_pow(trace(g,n),k,n)==trace(pw(g,k,n),n)
print('PASS 512 exact trace-power identities on composite or arbitrary odd moduli',flush=True)
counts=Counter()
for name in sys.argv[1:]:
 for line in Path(name).read_text().splitlines():
  r=json.loads(line);N=int(r['N']);p,q=map(int,r['postcheck']);assert p*q==N and isprime(p) and isprime(q);counts[r['status']]+=1
  if r['status']!='FACTOR':continue
  w=r['data'];d=int(r['factor']);v=int(w['d']);assert d in (p,q) and gcd(v,N)==d
  g=(1,1)
  for ell in primerange(2,r['B1']+1):
   if w['stage']=='stage1' and ell>int(w['pl']):break
   k=int(ell)
   while k<=r['B1']//ell:k*=int(ell)
   g=pw(g,k,N)
  assert g==(int(w['a']),int(w['b'])) and norm(g,N)==1
  if w['stage']=='stage1':assert (trace(g,N)-2)%N==v;ks=[1]
  else:
   m,j,pl,pr=map(lambda x:int(w[x]),('m','j','pl','pr'));assert j in (1,7,11,13) and (pl or pr)
   for h,a in ((pl,30*m-j),(pr,30*m+j)):
    if h:assert h==a and r['B1']<h<=r['B2'] and isprime(h)
   assert (trace(pw(g,30*m,N),N)-trace(pw(g,j,N),N))%N==v;ks=[30*m-j,30*m+j]
  assert any(pw(g,k,d)==(1,0) for k in ks)
  print('PASS factor',d,'closure ticks',[k for k in ks if pw(g,k,d)==(1,0)],'N',N,flush=True)
print('PASS dual Fibonacci conic replay',dict(counts))

#!/usr/bin/env python3
"""Exact Golden-pair icosian h30 neighborhood transport census. No floats."""
from itertools import permutations,product
from collections import Counter,defaultdict
from math import gcd
Z=(0,0); I=(2,0); H=(1,0); P=(0,1); M=(-1,1)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[0],-a[1]
def sub(a,b):return add(a,neg(b))
def mul(a,b):return a[0]*b[0]+a[1]*b[1],a[0]*b[1]+a[1]*b[0]+a[1]*b[1]
def signed(a,s):return a if s>0 else neg(a)
def parity(p):return sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))%2
def vertices():
 v=set()
 for k in range(4):
  for sign in (-1,1):
   a=[Z]*4;a[k]=signed(I,sign);v.add(tuple(a))
 for signs in product((-1,1),repeat=4):v.add(tuple(signed(H,s) for s in signs))
 base=[Z,H,P,M]
 for p in permutations(range(4)):
  if parity(p):continue
  for signs in product((-1,1),repeat=3):
   j=0;a=[]
   for k in p:
    if k==0:a.append(Z)
    else:a.append(signed(base[k],signs[j]));j+=1
   v.add(tuple(a))
 assert len(v)==120
 return sorted(v)
def qcon(a):return (a[0],neg(a[1]),neg(a[2]),neg(a[3]))
def qm(a,b):
 w,x,y,z=a;W,X,Y,V=b
 n=(sub(sub(sub(mul(w,W),mul(x,X)),mul(y,Y)),mul(z,V)),
    add(add(sub(mul(w,X),mul(z,Y)),mul(x,W)),mul(y,V)),
    sub(add(add(mul(w,Y),mul(z,X)),mul(y,W)),mul(x,V)),
    add(add(sub(mul(w,V),mul(y,X)),mul(x,Y)),mul(z,W)))
 assert all(c%2==0 and d%2==0 for c,d in n)
 return tuple((c//2,d//2) for c,d in n)
def dot(a,b):
 o=Z
 for x,y in zip(a,b):o=add(o,mul(x,y))
 return o
def power(a,k):
 o=(I,Z,Z,Z)
 while k:
  if k&1:o=qm(o,a)
  a=qm(a,a);k>>=1
 return o
def order(a):
 for k in (1,2,3,4,5,6,10):
  if power(a,k)==(I,Z,Z,Z):return k
 raise ValueError

def orbits(domain,action):
 unvisited=set(domain);out=[]
 while unvisited:
  x=min(unvisited);o=[]
  while x in unvisited:
   unvisited.remove(x);o.append(x);x=action(x)
  assert x==o[0]
  out.append(o)
 return out

#!/usr/bin/env python3
"""Independent symbolic differential chain proof and finite-curve checks."""
from random import Random
from math import gcd
from collections import Counter
from verify_h30_projective_closure import Mont,fields
from iam_prime_field_curve_probe_2026_12_08 import GF
from sympy import nextprime

def initial(k):
 r=(k*1134903170+918155951)//1836311903;return k-r,2*r-k

def chain(k):
 d,e=initial(k);assert d>0 and e>0;a,b,c=2,1,1;ops=[('double',1)]
 assert d*a+e*b==k
 while d!=e:
  if d<e:d,e=e,d;a,b=b,a;c=-c;ops.append(('swap',))
  if d>4*e and d%2==0:
   assert a-c==b;c=a+c;a*=2;d//=2;ops.append(('halve',))
  elif d>4*e and d%2 and e%2:
   b=a+b;a*=2;d=(d-e)//2;ops.append(('bothodd',))
  else:
   c=-b;b=a+b;d-=e;ops.append(('subtract',))
  assert d>0 and e>0 and d*a+e*b==k and a-b==c
 assert d*(a+b)==k
 return d,ops

def cost(d,ops):
 x,y=1,1 # initial double and final add
 for op in ops[1:]:
  if op[0] in ('halve','bothodd'):x+=1;y+=1
  elif op[0]=='subtract':y+=1
 if d>1:
  n=d.bit_length()-1;x+=n-1+(d%2==0);y+=n-1+(d%2==1);x+=1
 return x,y

def binarycost(k):
 n=k.bit_length()-1
 return n+(k%2==0),n-1+(k%2==1) # initial double, n-1 iterations; last only one

def applied(E,P,k):
 d,ops=chain(k);a=E.dbl(P);b=P;c=P
 for op in ops[1:]:
  if op[0]=='swap':a,b=b,a
  elif op[0]=='halve':c=E.diffadd(a,c,b);a=E.dbl(a)
  elif op[0]=='bothodd':b=E.diffadd(a,b,c);a=E.dbl(a)
  else:c,b=b,E.diffadd(a,b,c)
 z=E.diffadd(a,b,c);return E.ladder(d,z)

rng=Random(612080991);stats=Counter()
for k in list(range(5,20005))+[rng.randrange(5,50000001) for _ in range(30000)]:
 d,ops=chain(k);x,y=cost(d,ops);u,v=binarycost(k);assert x+y>=1
 stats['all']+=1;stats['binary_ops']+=u+v
 if x+y<u+v-1:stats['chain_selected']+=1;stats['selected_ops']+=x+y
 else:stats['selected_ops']+=u+v
print('PASS symbolic identities',dict(stats),flush=True)
# Actual finite field points, with field sizes large enough to distinguish sign,
# plus tiny fields to expose exceptional undefined projective reactions.
counts=Counter()
for p in (101,103,1009,10007,100003,100019,1000003,1000000007):
 for golden in (False,True):
  for F in fields(p,golden):
   for _ in range(4):
    try:E=Mont(F,rng.randrange(6,100000),rng.randrange(1,100000) if golden else 0)
    except (AssertionError,ValueError):continue
    for k in [5,7,11,19,89,101,1009]+[rng.randrange(5,50000001) for _ in range(10)]:
     Q=applied(E,E.xz(E.P),k);A=E.mul(k,E.P);assert E.on(A)
     if Q==(0,0):counts['undefined']+=1;continue
     assert E.match(Q,A),(p,k,Q,A);counts['finite']+=1
print('PASS independent affine finite-curve checks',dict(counts),flush=True)

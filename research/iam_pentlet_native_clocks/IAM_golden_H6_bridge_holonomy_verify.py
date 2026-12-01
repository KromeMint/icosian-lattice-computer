#!/usr/bin/env python3
"""Exact H6 bridge factorization and geometric loop transport.
Requires IAM_golden_scale_chord_verify.py and its dependencies.
Two distinct connections are compared: native group-difference transport
(flat) and the minimal-plane-rotation connection on normalized S^3.
The latter is a geometric diagnostic, not an assumed IAM signal law.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_scale_chord_verify import *
from math import sqrt,acos,degrees

# Integer golden limbs, doubled quaternion coordinates.
def rawmul(x,y):
 r=[0]*8
 signs=((1,1,1,1),(1,-1,1,-1),(1,-1,-1,1),(1,1,-1,-1))
 for a in range(4):
  for b in range(4):
   X,Y=x[2*a:2*a+2];Z,T=y[2*b:2*b+2];k=2*(a^b);sg=signs[a][b]
   r[k]+=sg*(X*Z+Y*T);r[k+1]+=sg*(X*T+Y*Z+Y*T)
 assert all(z%2==0 for z in r)
 return tuple(z//2 for z in r)
def rawbar(x):return x[:2]+tuple(-z for z in x[2:])
assert all(rawmul(v[i],v[j])==v[mul(i,j)] for i in range(120) for j in range(120))
faces={g:frozenset(nat[e]&nat[g]) for g in allg6}
triangles={frozenset(T) for T in itertools.combinations(hs,3)
           if all(b in nat[a] for a,b in itertools.combinations(T,2))}
assert len(triangles)==20 and triangles==set(faces.values())
assert len(faces)==len(set(faces.values()))==20
for g,T in faces.items():
 assert all(conj(g,a)==mul(inv[a],g) for a in T)
 a=min(T);b=conj(g,a);c=conj(g,b)
 assert set((a,b,c))==T and conj(g,c)==a
 assert mul(a,b)==mul(b,c)==mul(c,a)==g
assert all(sum(T<=M for T in faces.values())==2 for M in masks)
assert all(sum(T<=M for M in masks)==3 for T in faces.values())
print('20 H6 oriented generators biject onto 20 triangular faces of the native direction icosahedron')
print('all 60 cyclic factorizations ab=bc=ca=g; conjugation by g cycles the factors')
print('each of 30 phase masks contains two H6 faces; each of 20 faces belongs to three masks')
# Two native-edge moves, either both normalized or with first an inward
# scale step. A uniform scale has no effect on the normalized directions.
# Flat group-difference transport along a->b has left ratio b*a^-1.
def flat(path):
 A=e
 for x,y in zip(path,path[1:]):A=mul(mul(y,inv[x]),A)
 return A
# Minimal-plane rotation a->b on S^3 in Spin(4):
# x -> L*x*R; L=(1+b*a^-1)/sqrt(2+phi),
# R=(1+a^-1*b)/sqrt(2+phi).
# Products below store the unnormalized numerator of the four-edge loop.
def spin(path):
 L=R=v[e]
 for x,y in zip(path,path[1:]):
  L=rawmul(add(v[e],v[mul(y,inv[x])]),L)
  R=rawmul(R,add(v[e],v[mul(inv[x],y)]))
 return L,R
# The common denominator of a four-edge spin factor is (2+phi)^2
# = 5+5phi; doubled limbs for this real quaternion:
D=(10,10,0,0,0,0,0,0);D2=rawmul(D,D)
census=Counter()
for p in range(120):
 for g in allg6:
  q=mul(p,g)
  a=min(faces[g]);b=conj(g,a);c=conj(g,b)
  U=[mul(p,h) for h in (a,b,c)]
  assert set(U)==nat[p]&nat[q]
  assert all(flat([p,u,q])==mul(q,inv[p]) for u in U)
  loops=[]
  for i in range(3):
   u,w=U[i],U[(i+1)%3]
   path=[p,u,q,w,p]
   assert flat(path)==e
   L,R=spin(path)
   assert rawmul(L,rawbar(L))==D2 and rawmul(R,rawbar(R))==D2
   # Loop fixes p; in its local tangent frame it is quaternion conjugation.
   assert rawmul(rawmul(L,v[p]),R)==rawmul(D2,v[p])
   assert L[:2]==(8,11)
   revL,revR=spin(path[::-1])
   assert revL==rawbar(L) and revR==rawbar(R)
   assert L!=D
   loops.append(L)
   census['flat_identity']+=1;census['curved_nonidentity']+=1
  # Cyclically related route-pair loops; not scalar or commuting.
  assert len(set(loops))==3
  assert all(rawmul(x,y)!=rawmul(y,x) for x,y in itertools.combinations(loops,2))
  # Sequential comparisons P0 P1^-1, P1 P2^-1, P2 P0^-1 close.
  assert rawmul(rawmul(loops[2],loops[1]),loops[0])==rawmul(D2,D)
  # Cycle the bridge directions by native stabilizer action p*g*p^-1.
  H=v[mul(mul(p,g),inv[p])]
  for i in range(3):
   assert rawmul(rawmul(H,loops[i]),rawbar(H))==loops[(i+1)%3]
  census['noncommuting_triplet']+=1
print('all 2400 source/generator pairs:',census)
assert census=={'flat_identity':7200,'curved_nonidentity':7200,'noncommuting_triplet':2400}
ph=(1+sqrt(5))/2
print('minimal-plane loop spin scalar (8+11phi)/(10phi^2); tangent rotation degrees:',degrees(2*acos((8+11*ph)/(10*ph**2))))
for g in (F,inv[F]):
 a=min(faces[g]);b=conj(g,a);c=conj(g,b)
 print('F22.1 generator',g+1,'oriented bridge triple',[a+1,b+1,c+1])
print('PASS: native cyclic bridge factorization, phase-mask incidence, flat vs curved loop transport.')

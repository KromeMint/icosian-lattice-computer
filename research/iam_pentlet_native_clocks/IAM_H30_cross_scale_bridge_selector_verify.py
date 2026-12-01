#!/usr/bin/env python3
"""Exact bridge phase selection from the observed H5 and H6 directions.
Requires IAM_golden_scale_chord_verify.py (and its base certificate).
No absolute address/order/counter used by selection. It assumes an observed
oriented H6 destination and H5 witness at the source, not autonomous choice
of an initial frame. Tie convention: first vertex of an oriented face edge.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_scale_chord_verify import *

FACES={g:frozenset(nat[e]&nat[g]) for g in allg6}
BYFACE={T:g for g,T in FACES.items()}
FLAGS={(g,M) for g,T in FACES.items() for M in masks if T<=M}
assert len(FLAGS)==60
J=lambda a:conj(inv[g6],a)
on=lambda S:frozenset(J(h) for h in S)
C=rom['tick']
def census(S,f):
 S=set(S);counts=Counter()
 while S:
  a=next(iter(S));b=f(a);O={a}
  while b!=a:
   assert b not in O
   O.add(b);b=f(b)
  assert O<=S;S-=O;counts[len(O)]+=1
 return counts
for label,S,f,expected in [
 ('directions',hs,J,{3:4}),
 ('H6 faces',allg6,J,{1:2,3:6}),
 ('masks',masks,on,{3:10}),
 ('face-mask flags',FLAGS,lambda x:(J(x[0]),on(x[1])),{3:20})]:
 c=census(S,f);assert c==expected
 print('H30 relative',label,c)
assert {g for g in allg6 if J(g)==g}=={g6,inv[g6]}
print('fixed H6 generators',g6+1,inv[g6]+1)
for g in (F,inv[F]):print('F22.1 relative orbit',[g+1,J(g)+1,J(J(g))+1])

# Given a face and an adjacent-face mask, choose the vertex opposite their
# shared edge. Conversely any bridge vertex specifies exactly one mask.
D={}
for g,M in FLAGS:
 T=FACES[g]
 N=next(S for S in FACES.values() if S!=T and S<=M)
 a,=T-N
 assert (g,a) not in D
 D[g,a]=M
assert len(D)==60
assert all(D[J(g),J(a)]==on(M) for (g,a),M in D.items())

# Selector input is p (actual source event), q (actual oriented normalized
# H6 destination), W (actual H5 witness) and U (actual bridge junctions
# after dividing out the known positive common scale). No node order,
# numbering, or elapsed count enters choose(). Dot comparisons are exact.
def sign(a,b):
 z=2*a+b
 if z*b>=0:return (z>0)-(z<0) or (b>0)-(b<0)
 return ((z>0)-(z<0))*((z*z>5*b*b)-(z*z<5*b*b))
def compare(x,y):return sign(x[0]-y[0],x[1]-y[1])
def choose(p,q,W,U):
 A={a for a in U if all(compare(dot(W,a),dot(W,b))>=0 for b in U)}
 if len(A)==1:return next(iter(A)),1
 assert len(A)==2
 # Successor is the second factor in the native cyclic factorization.
 # In actual normalized node coordinates: successor(u)=p*u^-1*q.
 Z={a for a in A if mul(p,mul(inv[a],q)) in A}
 assert len(Z)==1
 return next(iter(Z)),2
# All cases and the one-step covariance law.
counts=Counter();flags=Counter();aligned=Counter();states={}
for p in range(120):
 W=rom['g5'][p]
 assert C[W]==rom['g5'][C[p]]
 for g,T in FACES.items():
  q=mul(p,g);U={mul(p,a) for a in T}
  u,tie=choose(p,q,W,U)
  a=mul(inv[p],u);M=D[g,a]
  assert a in T and M in masks
  counts[tie]+=1;flags[g,M]+=1
  pp,qq,WW=C[p],C[q],C[W]
  UU={C[x] for x in U}
  assert mul(inv[pp],qq)==J(g)
  up,tiep=choose(pp,qq,WW,UU)
  assert up==C[u] and tiep==tie
  ap=mul(inv[pp],up)
  assert ap==J(a) and D[J(g),ap]==on(M)
  states[p,g]=(a,M,tie)
  if g in (g6,inv[g6]):
   aligned[g,a]+=1
   assert ap!=a and J(g)==g
assert counts=={1:1200,2:1200}
assert set(flags.values())=={40} and len(flags)==60
assert set(aligned.values())=={40} and len(aligned)==6
print('H5 witness unique maxima / oriented ties resolved',counts)
print('all 60 flags selected 40 times each; all 6 aligned phases selected 40 times each')
print('2400 source/generator selections commute with one H30 tick')

# Sample whole combined cycles. Local relative state is 3-periodic.
# Pentlet phase is the established native (stride 1) or shadow (stride 3)
# position modulo five. The signed actual carrier follows C.
for p in range(120):
 for g in allg6:
  a0,M0,tie0=states[p,g];P=p;G=g
  seen={1:set(),3:set()};signed={1:set(),3:set()}
  for k in range(31):
   a,M,tie=states[P,G]
   assert tie==tie0
   assert (G,a,M)==(g,a0,M0) if k%3==0 else (G,a,M)!=(g,a0,M0)
   if k<15:
    for stride in (1,3):seen[stride].add((G,a,M,k*stride%5))
   if k<30:
    for stride in (1,3):signed[stride].add((P,G,a,M,k*stride%5))
   if k in (15,30):assert P==(anti[p] if k==15 else p)
   P=C[P];G=J(G)
  assert all(len(S)==15 for S in seen.values())
  assert all(len(S)==30 for S in signed.values())
print('all 2400 paired schedules: 15 relative bridge/pentlet states, 30 signed master-clock states')
print('native stride 1 and shadow stride 3 both pass; radii are not periodic under actual scale changes')
print('PASS: conditional geometric bridge selection, no route address or tick counter in selector.')

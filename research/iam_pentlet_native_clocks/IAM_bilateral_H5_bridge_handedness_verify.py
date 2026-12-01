#!/usr/bin/env python3
"""Bilateral H5 alignment, orientation reversal and golden shadow.
Pure Python exact golden limbs. Requires IAM_H30_cross_scale_bridge_selector_verify.py.
Witnesses are actual directed H5 endpoint events; no arbitrary tie rule.
The direction of the supplied H5 events is not derived from static geometry.
The shadow test is in normalized carrier coordinates, not physical scaling.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H30_cross_scale_bridge_selector_verify import *
from functools import cmp_to_key

def best(U,W):
 return {u for u in U if all(compare(dot(W,u),dot(W,v))>=0 for v in U)}
def scores(U,W,Z):
 return {u:add(dot(W,u),dot(Z,u)) for u in U}
def ranked(V):
 return sorted(V,key=cmp_to_key(lambda u,w:compare(V[u],V[w])))
def sig(t):return (t[0]+t[1],-t[1])
# Golden field automorphism followed by an orientation-preserving spatial
# coordinate change (swap i,j and negate k) to restore canonical node set.
def sigma(x):
 y=tuple(z for a,b in zip(x[::2],x[1::2]) for z in (a+b,-b))
 return y[:2]+y[4:6]+y[2:4]+tuple(-z for z in y[6:])
S=[lookup[sigma(x)] for x in v]
assert all(S[S[p]]==p for p in range(120))
assert all(S[mul(p,q)]==mul(S[p],S[q]) and dot(S[p],S[q])==sig(dot(p,q))
           for p in range(120) for q in range(120))
assert all({S[x] for x in nat[p]}==sha[S[p]] for p in range(120))

Census=Counter();rankclasses=Counter();shadow=Counter();stride=Counter();gaprel=Counter()
for p in range(120):
 W=rom['g5'][p]
 # H5 witness can also be derived from the simultaneous observed master
 # tick and right H6 step: C(p)*r^-1*p = g5*p.
 r=mul(p,g6)
 assert mul(mul(C[p],inv[r]),p)==W
 for g,T in FACES.items():
  q=mul(p,g);U={mul(p,h) for h in T};Z=rom['g5'][q]
  assert mul(mul(C[q],inv[mul(q,g6)]),q)==Z
  A,B=best(U,W),best(U,Z)
  assert sorted((len(A),len(B)))==[1,2] and len(A&B)==1
  u,=A&B
  V=scores(U,W,Z);N=ranked(V)
  assert len(set(V.values()))==3 and N[-1]==u
  assert choose(p,q,W,U)[0]==choose(q,p,Z,U)[0]==u
  assert ranked(scores(U,Z,W))==N
  assert ranked(scores({C[x] for x in U},C[W],C[Z]))==[C[x] for x in N]
  # Literal dot limbs use a common denominator 4.
  lo,mid,hi=(V[x] for x in N)
  gap=sub(mid,lo);assert sub(hi,mid)==gap
  assert mid==(-2,-2) and gap in ((4,-2),(-2,2))
  rankclasses[gap]+=1
  gaprel[gap,dot(conj(inv[p],g5),g)]+=1
  assert set(scores(U,p,q).values())=={(0,4)}
  assert set(scores(U,power(rom['g5'],p,5),power(rom['g5'],q,5)).values())=={(0,4)}
  # Compare all directed H5 steps, including reversal.
  for j in (1,2,3,4):
   Vj=scores(U,power(rom['g5'],p,j),power(rom['g5'],q,j))
   assert ranked(Vj)==(N if j%2 else N[::-1])
   stride[j]+=1
   if j==4:
    # Removing the arrow of time (symmetrizing forward/backward)
    # removes all discrimination; no unique static maximizer remains.
    assert {add(V[x],Vj[x]) for x in U}=={(-4,-4)}
  # The normalized conjugate embedding maps bridges to shadow bridges.
  UU={S[x] for x in U};assert UU==sha[S[p]]&sha[S[q]]
  VS=scores(UU,S[W],S[Z])
  assert all(VS[S[x]]==sig(V[x]) for x in U)
  assert len(set(VS.values()))==3
  NS=ranked(VS)
  expected=[S[x] for x in (N if gap==(4,-2) else N[::-1])]
  assert NS==expected
  shadow['preserved' if NS[-1]==S[u] else 'reversed']+=1
  # Native H30 transport also commutes with conjugating the whole system.
  assert ranked(scores({S[C[x]] for x in U},S[C[W]],S[C[Z]]))==[S[C[x]] for x in (N if gap==(4,-2) else N[::-1])]
  Census[len(A),len(B)]+=1
assert Census=={(1,2):1200,(2,1):1200}
assert rankclasses=={(4,-2):1200,(-2,2):1200}
assert shadow=={'preserved':1200,'reversed':1200}
assert stride=={j:2400 for j in (1,2,3,4)}
print('bilateral unique selector:',Census,'all 2400 consistent under endpoint reversal, H30 and former tie rule')
print('scores are equally spaced; center -phi^2/2; gaps phi^-2/2 and phi^-1/2:',rankclasses)
assert gaprel=={((4,-2),(0,0)):600,((4,-2),(0,-2)):600,((-2,2),(2,-2)):600,((-2,2),(-2,0)):600}
print('gap class from relative H5/H6 dot limbs:',gaprel)
print('H5 strides 0 and 5: all three scores equal phi')
print('H5 stride 1,3 preserve all ranks; 2,4 reverse all ranks:',stride)
print('forward + backward score constant -phi^2 on all three junctions in every case')
print('normalized golden conjugation preserves/reverses ranks:',shadow)
print('conjugate gap class phi^-2/2 preserves; phi^-1/2 reverses')
print('H5 witness recoverable at either endpoint from observed C and right H6 step')
print('PASS: bilateral geometry selects uniquely given directed references; static time-symmetrized score cannot select.')

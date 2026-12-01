#!/usr/bin/env python3
"""Two-carrier conditional ternary permutation from a shared pentlet edge.
Exact arithmetic. Requires IAM_golden_ternary_transport_verify.py and
IAM_golden_H6_bridge_holonomy_verify.py (and their dependencies).
The gate is an algebraic interaction candidate, not physical dynamics.
It assumes two distinguishable active face incidences and observed frames.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_ternary_transport_verify import *
 from IAM_golden_H6_bridge_holonomy_verify import rawmul,rawbar

def conjraw(g,x):return rawmul(rawmul(g,x),rawbar(g))
def axis4(g,m):
 # The raw geometric commutator is phi^-1 times a native pure unit.
 return phi(sub(rawmul(g,m),rawmul(m,g)))

# A single shared edge gives the hinge, face origins and conditional
# rotation algebra. Ordering below is used ONLY by the verifier to compare
# with a conventional ternary truth table, not by the actual gate formula.
def hinge(a,b):return sub(add(a,b),(0,2,0,0,0,0,0,0))
def gate(G,r,b0,x,y,reverse=False):
 m=conjraw(r,x)
 w=rawmul(axis4(G,b0),axis4(G,m))
 if reverse:w=rawbar(w)
 return conjraw(w,y)

# The golden-conjugate carrier uses sigma(phi)=1-phi in the
# commutator normalization; it must not reuse the native positive phi.
def shadow_axis(G,m):
 d=sub(rawmul(G,m),rawmul(m,G))
 return sub(d,phi(d))
def shadow_gate(G,r,b0,x,y):
 m=conjraw(r,x)
 w=rawmul(shadow_axis(G,b0),shadow_axis(G,m))
 return conjraw(w,y)
cases=Counter();words=Counter()
for M in masks:
 pairs=[(g,T) for g,T in FACES.items() if T<=M]
 assert len(pairs)==2
 for (g,A),(G,B) in (pairs,pairs[::-1]):
  a,b=A&B
  r=hinge(v[a],v[b]);ri=lookup[r]
  assert r[:2]==(0,0) and rawmul(r,r)==v[anti[e]]
  assert conj(ri,a)==b and conj(ri,g)==G
  assert {conj(ri,x) for x in A}==B
  a0,=A-B;b0,=B-A
  assert conj(ri,a0)==b0
  AA=[conj(qpow(g,j),a0) for j in range(3)]
  BB=[conj(qpow(G,j),b0) for j in range(3)]
  assert [conj(ri,x) for x in AA]==BB
  for m in B:
   h=lookup[axis4(v[G],v[m])]
   assert dot(e,h)==dot(h,G)==dot(h,m)==(0,0)
  # Independent information channel test: unordered occupancy loses one
  # ordered state pair, despite all nine face-incidence pairs being distinct.
  assert len({frozenset((x,y)) for x in A for y in B})==8
  assert sum(x==y for x in A for y in B)==2
  assert len({(v[x],scale(v[y])) for x in A for y in B})==9
  for i,x in enumerate(AA):
   m=conjraw(r,v[x]);w=rawmul(axis4(v[G],v[b0]),axis4(v[G],m))
   assert lookup[w] in {qpow(G,i),anti[qpow(G,i)]}
   words[i,w[:2]]+=1
   for j,y in enumerate(BB):
    z=gate(v[G],r,v[b0],v[x],v[y])
    assert z==v[BB[(i+j)%3]]
    # Exact covariance under relative master-clock action and conjugate
    # shadow. The H30 left action is handled by the translated source test.
    assert gate(v[J(G)],v[J(ri)],v[J(b0)],v[J(x)],v[J(y)])==v[J(lookup[z])]
    assert shadow_axis(sigma(v[G]),sigma(m))==sigma(axis4(v[G],m))
    assert shadow_gate(sigma(v[G]),sigma(r),sigma(v[b0]),sigma(v[x]),sigma(v[y]))==sigma(z)
    assert sigma(r)==sub(add(sigma(v[a]),sigma(v[b])),(2,-2,0,0,0,0,0,0))
    assert gate(v[G],r,v[b0],v[x],z,True)==v[y]
    # Verify the conditional conjugation agrees with the two native
    # endpoint-exchanging reversals, with the intermediate frame restored.
    _,Zm=gates[G,lookup[m]]
    _,Z0=gates[G,b0]
    assert lookup[z]==Z0[Zm[y]]
    # All translated sources; the local active directions are recovered by
    # products with the observed source inverse, not numbered addresses.
    for p in range(120):
     X=rawmul(v[p],v[x]);Y=rawmul(v[p],v[y])
     xlocal=rawmul(rawbar(v[p]),X);ylocal=rawmul(rawbar(v[p]),Y)
     Z=rawmul(v[p],gate(v[G],r,v[b0],xlocal,ylocal))
     assert Z==v[mul(p,BB[(i+j)%3])]
     assert rawmul(v[p],gate(v[G],r,v[b0],xlocal,rawmul(rawbar(v[p]),Z),True))==Y
     cases['translated ordered state pairs']+=1
    cases['relative reversible states']+=1
  # Truth table is bijective and cannot factor into separate one-carrier
  # permutations: the target changes with control for every fixed target.
  table={(i,j):(i,(i+j)%3) for i in range(3) for j in range(3)}
  assert len(set(table.values()))==9
  assert all(len({table[i,j][1] for i in range(3)})==3 for j in range(3))
  cases['oriented mask interactions']+=1
assert cases=={'translated ordered state pairs':64800,'relative reversible states':540,'oriented mask interactions':60}
print('exact hinge r=a+b-phi and commutator axis h=phi*(G*m-m*G)')
print('all 30 masks in both orientations; 60 relative conditional interactions')
print('control-dependent rotation w lies in +/-G^i; rank used only in verification')
print('coupled operation (i,j)->(i,i+j mod 3), inverse (i,j)->(i,j-i mod 3)')
print('all 64800 source/mask/ordered-state tests and their inverses pass')
print('all 540 relative states commute with master-clock frame transport and golden conjugation')
print('bare unlabelled occupancy: 8 patterns for 9 ordered pairs; 2 coincident pairs per mask')
print('distinct face incidences or different-scale events preserve all 9 ordered states')
print('PASS: exact native conditional ternary permutation, not a physical coupling proof.')

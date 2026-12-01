#!/usr/bin/env python3
"""Connect the already verified lag-completed H5 selector to H24/H6 incidence.
The response tensors are the preceding balanced quadratic diagnostics;
no new frustration dynamics or physical coupling law is assumed.
Requires both native lag and tetrahedral holonomy certificates.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_dual_carrier_tetrahedral_holonomy_verify as t
 import IAM_H5_lag_parallel_network_verify as n
 import IAM_H24_flux_residual_verify as h24
from itertools import combinations,product
from collections import Counter
families=[set(H)&set(t.allg6) for H in h24.H.values()]
assert len(families)==5 and all(len(H)==8 for H in families)
F=set(t.allg6)
labels={g:frozenset(i for i,H in enumerate(families) if g in H) for g in F}
assert Counter(labels.values())=={frozenset(k):2 for k in combinations(range(5),2)}
assert all(labels[g]==labels[t.inv[g]] for g in F)
# Actual face-adjacency graph: two faces share an edge.
adj={g:{G for G in F if G!=g and len(n.FACES[g]&n.FACES[G])==2} for g in F}
assert all(len(adj[g])==3 for g in F)
assert all({labels[G] for G in adj[g]}=={k for k in labels.values() if not (k&labels[g])} for g in F)
print('20 oriented H6 faces project to ten unordered H24 pairs; each adjacent face moves to a disjoint pair (Petersen quotient).')
# Gram projectors Q=(12I-x*x^T)/24, native x=4 Im(g).
Qs={}
for g in F:
 x=(0,0)+tuple(2*a for a in t.v[g][2:])
 assert t.dq(x,x)==(12,0)
 Qs[g]=[[t.minus2((12 if i==j else 0,0),t.outpair(x,x)[i][j]) for j in range(3)] for i in range(3)]
 assert Qs[g]==Qs.get(t.inv[g],Qs[g])
for g in F:
 for G in adj[g]:
  A,B=Qs[g],Qs[G]
  assert t.mt(t.mm(A,B))==(224,0)
  assert t.fn(t.md(t.mm(A,B),t.mm(B,A)))==(10240,0)
print('Actual adjacent H6 tensors: trace(Qg QG)=7/18; squared commutator norm=5/162.')
# Five-phase words verified by the earlier boundary-lag certificate,
# native phase order 1,2,3,4,0; shadow phase order 3,1,4,2,0.
census=Counter();returns=Counter();paths=Counter();response=Counter()
words=Counter()
def tm(a):return [list(x) for x in zip(*a)]
def ma(a,b):return [[t.pairadd(a[i][j],b[i][j]) for j in range(3)] for i in range(3)]
def mz():return [[(0,0) for j in range(3)] for i in range(3)]
def mi(d=1):return [[(d if i==j else 0,0) for j in range(3)] for i in range(3)]
def ms(a,n):return [[t.scale2(x,n) for x in row] for row in a]
# Polynomial in alpha=epsilon/24, since Q matrices use denominator 24.
def coeff(W):
 P=[mi()]
 for g in W:
  Q=Qs[g];N=[mz() for _ in range(len(P)+1)]
  for i,M in enumerate(P):
   N[i]=ma(N[i],M)
   N[i+1]=ma(N[i+1],t.mm(Q,M))
  P=N
 return P
for p in range(120):
 A=n.network[p,1][0];B=n.network[p,2][0]
 for P in (A,B):
  for g,G in P.items():
   assert G in adj[g] and not (labels[g]&labels[G])
   assert len(set(range(5))-labels[g]-labels[G])==1
 for i,H in enumerate(families):
  assert all(A[g] not in H and B[g] not in H for g in H)
  for name,word in [('native',(A,B,A,B,A)),('shadow',(A,A,B,B,A))]:
   end=[];returns0=[]
   for g in H:
    x=g;walk=[]
    for P in word:
     x=P[x];walk.append(x)
    end.append(x)
    visits=tuple(x in H for x in walk);paths[name,visits]+=1
    # Fifth-order response diagnostic along actual selected forward edge path,
    # destination projectors only. Reversing order transposes the product.
    L=[Qs[y] for y in walk]
    X=L[0]
    for Y in L[1:]:X=t.mm(Y,X)
    Y=L[-1]
    for Z in L[-2::-1]:Y=t.mm(Z,Y)
    assert Y==[list(z) for z in zip(*X)]
    response[name, X!=Y]+=1
    words[name,tuple(min(y,t.inv[y]) for y in walk)]+=1
   census[name,sum(x in H for x in end),len(set(end))]+=1
print('Five-step selected-edge endpoint census across 120 sources x 5 H24 families:',sorted(census.items()))
print('Visit histories relative to starting H24:',sorted(paths.items()))
print('Five destination balanced projectors: noncommuting reversal diagnostic:',sorted(response.items()))
assert census=={('native',0,7):600,('shadow',2,6):600}
assert response=={('native',False):4800,('shadow',True):4800}
# Equal weighting diagnostic, not a derived frustration-update law.
# Use existing epsilon=1/10 as the scalar in I+epsilon*Q.
# All coefficients are exact integers in Q(phi); evaluate alpha=1/240.
polyc=Counter();pal=Counter();epsc=Counter()
for (name,W),count in words.items():
 P=coeff(W)
 degrees=tuple(i for i,M in enumerate(P) if M!=tm(M))
 polyc[name,degrees]+=count
 pal[name,W==W[::-1]]+=count
 Z=mz()
 for i,M in enumerate(P):Z=ma(Z,ms(M,240**(5-i)))
 epsc[name,Z!=tm(Z)]+=count
print('Axis word palindrome census:',sorted(pal.items()))
print('Order-sensitive coefficients of product (I+epsilon*Q):',sorted(polyc.items()))
print('Equal epsilon=1/10 diagnostic: reversal asymmetry census:',sorted(epsc.items()))
print('PASS: boundary-completed pentlet selector connected to H24 incidence and balanced face tensors.')

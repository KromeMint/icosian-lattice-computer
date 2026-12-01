#!/usr/bin/env python3
"""Dodecahedral H6 hinge holonomy and conditional-coupling sweep.
Requires IAM_golden_ternary_transport_verify.py and dependencies.
Hinge transport and sequential coupled-state sweeps are different maps.
Sweep order is prescribed, not established as autonomous signal dynamics.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_ternary_transport_verify import *

E={};adj=defaultdict(set);edge_cells={}
for M in masks:
 (g,T),(G,U)=[(g,T) for g,T in FACES.items() if T<=M]
 a,b=T&U;r=lookup[sub(add(v[a],v[b]),(0,2,0,0,0,0,0,0))]
 assert conj(r,g)==G and qpow(r,2)==anti[e]
 E[g,G]=(r,next(iter(T-U)));E[G,g]=(r,next(iter(U-T)))
 adj[g].add(G);adj[G].add(g)
 edge_cells[frozenset((g,G))]=frozenset((a,b))
assert len(adj)==20 and all(len(L)==3 for L in adj.values())
assert len(E)==60 and len(edge_cells)==30

def oriented_edges(gs):return list(zip(gs,gs[1:]+gs[:1]))
def loop(gs):
 w=e
 for a,b in oriented_edges(gs):w=mul(E[a,b][0],w)
 return w
def exponent(w,g):return next(k for k in range(6) if qpow(g,k)==w)
rings={};boundaries={};elementary=Counter();sweeps=Counter()
allstates=set(itertools.product(range(3),repeat=5))
for h in hs:
 for g,T in FACES.items():
  if h not in T:continue
  ring=[conj(qpow(h,k),g) for k in range(5)]
  rings[h]=ring
  boundaries[h]=set(oriented_edges(ring))
  assert len(set(ring))==5
  for d in (1,-1):
   gs=ring if d==1 else ring[:1]+ring[:0:-1];w=loop(gs)
   assert exponent(w,g)==(2 if d==1 else 1)
   assert all(conj(w,u)!=u for u in T)
   elementary[d,exponent(w,g)]+=1
   # If the inverse spin lift is used on reversed edges, the inverse
   # circuit is g^-2; the symmetric positive-edge representatives
   # instead give -g^-2=g. Projective action is identical.
   if d==-1:assert anti[w]==qpow(g,4)
   # All five faces contain h, a common nonarbitrary reference vertex.
   A={a:[conj(qpow(a,k),h) for k in range(3)] for a in gs}
   offsets=[A[a].index(E[a,b][1]) for a,b in oriented_edges(gs)]
   assert offsets==[1 if d==1 else 2]*5
   # Direct edge geometry for all ordered local states.
   for a,b in oriented_edges(gs):
    r,a0=E[a,b];_,b0=E[b,a]
    A0=[conj(qpow(a,k),a0) for k in range(3)]
    B0=[conj(qpow(b,k),b0) for k in range(3)]
    assert [conj(r,u) for u in A0]==B0
    for x,y in itertools.product(A[a],A[b]):
     z=conj(qpow(b,A0.index(x)),y)
     assert z==A[b][(A[b].index(y)+A[a].index(x)-A[a].index(a0))%3]
   def sweep(x,reverse=False):
    x=list(x)
    for i in (range(4,-1,-1) if reverse else range(5)):
     j=(i+1)%5
     x[j]=(x[j]+(-1 if reverse else 1)*(x[i]-offsets[i]))%3
    return tuple(x)
   assert all(sweep(sweep(x),True)==x for x in allstates)
   unseen=set(allstates);sizes=Counter()
   while unseen:
    x=next(iter(unseen));y=sweep(x);O={x}
    while y!=x:
     assert y not in O
     O.add(y);y=sweep(y)
    assert O<=unseen;unseen-=O;sizes[len(O)]+=1
   assert sizes=={1:1,2:1,6:1,13:2,26:2,78:2}
   assert sweep((offsets[0],)*5)==(offsets[0],)*5
   sweeps[d]+=1
assert elementary=={(1,2):60,(-1,1):60}
print('elementary H6 pentagonal loop: + direction g^2, - direction g (same hinge representatives)',elementary)
print('all 120 oriented/start-indexed 5-gate sweeps: orbit counts {1:1,2:1,6:1,13:2,26:2,78:2}')
print('243 states; fixed point unique; exact maximal sweep period 78; inverse sweeps pass')
# All pentagonal rings form a coherently oriented cellulation.
for edge,hs2 in edge_cells.items():
 a,b=tuple(edge);h,j=tuple(hs2)
 assert ((a,b) in boundaries[h])!=((a,b) in boundaries[j])
 assert ((b,a) in boundaries[h])!=((b,a) in boundaries[j])
# Enumerate all unoriented simple cycles (min vertex first, reverse excluded).
cycles=[]
for s in adj:
 def dfs(path):
  for a in adj[path[-1]]:
   if a==s and len(path)>=3 and path[1]<path[-1]:cycles.append(path[:])
   elif a>s and a not in path:dfs(path+[a])
 dfs([s])
# Cut the dual cellulation along the cycle. Determine oriented interior by
# boundary edges; verify loop flux is sum of elementary projective flux.
celladj=defaultdict(list)
for E0,F0 in edge_cells.items():
 h,j=tuple(F0);celladj[h].append((j,E0));celladj[j].append((h,E0))
lengths=Counter();flux=Counter();joint=Counter()
for gs in cycles:
 B=set(oriented_edges(gs));cut={frozenset(e0) for e0 in B}
 s,t=next(iter(B));H=edge_cells[frozenset((s,t))]
 h,=[h for h in H if (s,t) in boundaries[h]]
 inside={h};front=[h]
 for h in front:
  for j,edge in celladj[h]:
   if edge not in cut and j not in inside:inside.add(j);front.append(j)
 assert 0<len(inside)<12
 # Check entire oriented boundary of selected cells.
 bound=set()
 for h in inside:
  for a,b in boundaries[h]:
   if (b,a) in bound:bound.remove((b,a))
   else:bound.add((a,b))
 assert bound==B
 k=exponent(loop(gs),gs[0])
 assert k%3==2*len(inside)%3
 lengths[len(gs)]+=1;flux[k%3]+=1
 joint[len(gs),len(inside),k%3]+=1
print('simple cycle count',len(cycles),'by length',dict(sorted(lengths.items())))
print('projective loop holonomy census',dict(sorted(flux.items())))
print('all simple cycles obey exponent = 2 * oriented enclosed pentagon count mod 3')
print('projective global flux 12*2=0 mod 3; elementary flux nonzero')
print('PASS: H6 network hinge holonomy and conditional-coupling sweeps.')

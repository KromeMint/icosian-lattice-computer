#!/usr/bin/env python3
"""Exact link between H6 commutator basins and H24 circulation simplex."""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H24_flux_residual_verify import *
D=Counter()
for b in allg6:
 fixed={q for q in Qs if b in H[q]}
 assert len(fixed)==2
 q,r=list(fixed)
 assert H[q]&H[r]==frozenset(qpow(b,k) for k in range(6))
 terminal=set()
 for h in hs:
  x=h;walk=[]
  while x not in walk:walk.append(x);x=mul(inv[x],conj(inv[b],x))
  T=frozenset(walk[walk.index(x):]);terminal.add(T|{anti[a] for a in T}|{e,anti[e]})
 assert terminal==fixed
 assert Counter(len({frozenset(conj(qpow(b,k),a) for a in q0) for k in range(3)}) for q0 in Qs)=={1:2,3:3}
 for s in (1,-1):
  X=basis[s]
  assert sy.Matrix(((EA[b]-I30)@X).tolist()).rank()==2
  assert rank3((EA[b]-I30)@X)==2
  u=Vall[s][q]-Vall[s][r]
  assert np.array_equal(EA[b]@u,u)
 D[frozenset(fixed)]+=1
assert len(D)==10 and set(D.values())=={2}
print('PASS: 20 oriented H6 arms correspond to 10 H24 simplex edges; terminal Q8 basins equal fixed pair; both parity differences fixed.')

#!/usr/bin/env python3
"""Exact H24/Q8 structure of the rank-eight circulation residual.
Requires IAM_golden_flux_sector_transport_verify.py (and dependencies).
The residual is edge-state information, not a gauge-invariant physical
force by itself. Central spinor signs act trivially on this edge module.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_flux_sector_transport_verify import *
from math import gcd
from functools import reduce

def edge_action(f):
 X=np.zeros((30,30),dtype=np.int64)
 for j in range(30):
  a,b=[cells[np.where(B[:,j]==s)[0][0]] for s in (-1,1)]
  X[:,j]=edgevec(f(a),f(b))
 return X
A0=edge_action(lambda h:inv[h])
EA=[edge_action(lambda h:conj(g,h)) for g in range(120)]
Q=16*I30-Y # 15 times the real orthogonal residual projector
assert np.array_equal(Q,Q.T) and np.array_equal(Q@Q,15*Q)
assert np.array_equal(Q@A0,A0@Q) and np.array_equal(A0@A0,I30)
assert all(np.array_equal(X@Q,Q@X) for X in EA)
assert all(np.array_equal(EA[g],EA[anti[g]]) for g in range(120))
assert not np.any(B@Q)
assert sy.Matrix(Q.tolist()).rank()==8 and np.trace(Q)==120
# Enumerate actual Q8 subgroups, by orthogonal pure icosians.
pure=[a for a in range(120) if dot(e,a)==(0,0)]
Qs=set()
for a,b in itertools.combinations(pure,2):
 if dot(a,b)==(0,0):
  c=mul(a,b)
  Qs.add(frozenset((e,anti[e],a,anti[a],b,anti[b],c,anti[c])))
assert len(Qs)==5
H={q:frozenset(g for g in range(120) if frozenset(conj(g,a) for a in q)==q) for q in Qs}
assert all(len(q)==8 and len(H[q])==24 for q in Qs)
assert all(len(h&k)==6 for h,k in itertools.combinations(H.values(),2))
assert all(all(mul(a,b) in H[q] for a in H[q] for b in H[q]) for q in Qs)
assert len({frozenset(S[a] for a in q) for q in Qs})==5
assert sum(frozenset(S[a] for a in q)==q for q in Qs)==3

# Check parity-specific character and subgroup lines. 30*projector:
# (I +/- A0)*(16I-Y). Average over Q8 or its normalizer.
basis={};Vall={}
for sign in (1,-1):
 Qp=(I30+sign*A0)@Q
 assert np.trace(Qp)==120 and sy.Matrix(Qp.tolist()).rank()==4
 for q in Qs:
  R=sum(EA[g] for g in q)@Qp
  H0=sum(EA[g] for g in H[q])@Qp
  assert np.array_equal(3*R,H0) and np.trace(R)==240
  assert sy.Matrix(R.tolist()).rank()==1
  # Q8 acts via V4; each nonidentity projective element has trace zero.
  for g in q:
   assert np.trace(EA[g]@Qp)==(120 if g in (e,anti[e]) else 0)
 q0=next(iter(Qs));R=sum(EA[g] for g in q0)@Qp
 seed=next(R[:,i] for i in range(30) if np.any(R[:,i]))
 seed=seed//reduce(gcd,[int(a) for a in seed])
 V={}
 for g in range(120):
  q=frozenset(conj(g,a) for a in q0);x=EA[g]@seed
  if q in V:assert np.array_equal(V[q],x)
  V[q]=x
 X=np.stack(list(V.values()),axis=1)
 assert np.array_equal(X.T@X,30*np.eye(5,dtype=np.int64)-6*np.ones((5,5),dtype=np.int64))
 assert not np.any(X.sum(axis=1)) and not np.any(B@X)
 assert np.array_equal(A0@X,sign*X)
 assert sy.Matrix(X.tolist()).rank()==rank3(X)==4
 # The conjugate transport T2=2M acts by a subgroup permutation.
 for q,x in V.items():assert np.array_equal(T2@x,V[frozenset(S[a] for a in q)])
 # The modular residual N image equals the same primitive lattice span.
 Np=(I30+sign*A0)@N%3
 assert rank3(Np)==4 and rank3(np.column_stack((Np,X)))==4
 assert not np.any(N@X%3)
 # Fixed line in characteristic three, where H24 averaging is not legal.
 X4=X[:,:4]
 for q in Qs:
  for group in (q,H[q]):
   assert rank3(np.vstack([(EA[g]-I30)@X4 for g in group]))==3
 basis[sign]=X;Vall[sign]=V
assert rank3(np.column_stack((basis[1],basis[-1])))==8

# Determine whether a flux-invisible residual may be excited by an
# otherwise flux-invisible input. rank([B;R])-rank(B)=rank(R|ker B).
assert rank3(B)==11 and rank3(D0)==19 and not np.any(B@D0%3)
Rp=(I30+A0)@N%3;Rm=(I30-A0)@N%3
assert rank3(np.vstack((B,Rp)))-rank3(B)==0
assert rank3(np.vstack((B,Rm)))-rank3(B)==4
assert rank3(Rp@D0)==0 and rank3(Rm@D0)==4
# Even flux space has dimension five in characteristic three; the
# uniform vector lies within it since 12=0 mod3. R+ annihilates that line.
Aaug=np.vstack((B,Rp))
rhs=np.concatenate((np.ones(12,dtype=np.int64),np.zeros(30,dtype=np.int64)))
assert rank3(np.column_stack((Aaug,rhs)))==rank3(Aaug)
print('five Q8 subgroups, five H24 normalizers, H24 intersections order 6')
print('rank-eight real residual splits 4+4 by antipodal parity')
print('each parity: Q8 and H24 share one invariant line; signed center acts trivially')
print('five primitive lines in each parity have Gram 30I-6J; simplex rank 4')
print('2M permutes the five lines by golden conjugation: 3 fixed, 2 exchanged')
print('same primitive lines span both rank-four ternary residual images; fixed lines agree')
print('even modular residual factors through flux (rank4, uniform kernel); odd residual reachable within pure circulation (rank4)')
print('ker B = im D0; residual is gauge-invisible if edges are connection variables')
print('PASS: exact H24/Q8 residual correspondence in real and ternary carriers.')

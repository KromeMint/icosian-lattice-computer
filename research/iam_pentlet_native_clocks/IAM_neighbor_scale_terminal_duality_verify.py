#!/usr/bin/env python3
"""Compare terminal Q8 basin sizes for native and two shadow-related strides."""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_golden_scale_chord_verify import *
for b in allg6:
 T={}
 for s in (1,2,3):
  N=Counter()
  for h in hs:
   x=qpow(h,s);walk=[]
   while x not in walk:
    walk.append(x);x=mul(inv[x],conj(inv[b],x))
   Q=frozenset(walk[walk.index(x):]);Q=Q|{anti[z] for z in Q}|{e,anti[e]}
   N[Q]+=1
  T[s]=N
 assert len(T[1])==2 and set(T[1])==set(T[2])==set(T[3])
 assert sorted(T[1].values())==[3,9] and T[2]==T[3]
 assert all(T[1][Q]+T[2][Q]==12 for Q in T[1])
print('PASS: all 20 H6 arms: stride 1 Q8 basins 9:3, strides 2 and 3 exchange them to 3:9.')

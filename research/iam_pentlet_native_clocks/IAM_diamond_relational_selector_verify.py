#!/usr/bin/env python3
"""Source-free oriented two-lane readout for antipodal diamond phases.
Requires IAM_diamond_holonomy_verify.py in same directory; pure Python 3.
The readout uses directed incoming transitions and the relative displacement
of two coexisting arithmetic events. Assumes four arithmetic lanes and two
residue lanes have already been established and can be observed together.
No absolute source/endpoint label, duration counter, or payload is used.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_diamond_holonomy_verify import *
from functools import lru_cache
from collections import Counter,defaultdict
# Build C4 residue labels from the established phase geometry and bridge.
@lru_cache(None)
def D(M,k):
 return tuple(tuple(sum(axes.index(frozenset(conj(qpow(h,k),x) for x in A))==j for h in M) for j in range(6)) for A in axes)
@lru_cache(None)
def fixed(M):
 h,k=next((h,k) for h,k in itertools.combinations(M,2) if frozenset({h,k}|(nat[h]&nat[k]&set(hs)))==M)
 r=next(g for g in range(120) if conj(g,h)==k and conj(g,k)==h)
 f={i for i,A in enumerate(axes) if frozenset(conj(r,x) for x in A)==A}
 d=D(M,1);mp=set()
 for i,j in itertools.combinations(range(6),2):
  if sum(abs(row[i]-row[j]) for row in d)==2:mp.update([i,j])
 assert len(f&mp)==len(f-mp)==1
 return next(iter(f&mp)),next(iter(f-mp))
def proj(x):return min(x,anti[x])
@lru_cache(None)
def native_direction(g):
 if g in hs:return g
 if g in sha[e]:
  h=qpow(g,7)
  assert h in hs and qpow(h,3)==g
  return h
 raise ValueError("Not a native/shadow directed carrier edge")
@lru_cache(None)
def signatures(h,j):
 return {proj(mul(inv[qpow(h,n)],qpow(j,n))):n for n in range(5)}
for h,j in itertools.permutations(hs,2):
 if axis[h]!=axis[j]:assert len(signatures(h,j))==5
print('all 120 ordered distinct-axis direction pairs: five distinct projective relative signatures')
# Compare actual current nodes; take incoming edge displacement to establish local directions.
def decode_two(u,v,U,V):
 h,j=native_direction(mul(inv[u],U)),native_direction(mul(inv[v],V))
 return signatures(h,j)[proj(mul(inv[U],V))]
# A more detailed check that the distance-only descriptions of residues do
# not separate desired and non-desired carriers.
def dotprofile(h,M,n,prev):
 x=qpow(h,n);X=qpow(h,prev)
 Y=[qpow(y,n) for y in M];Z=[qpow(y,prev) for y in M]
 return tuple(sorted((dot(x,y),dot(X,y),dot(x,z),dot(X,z)) for y,z in zip(Y,Z)))
ambig=defaultdict(set)
for M in masks:
 a,b=fixed(M)
 for stride in (1,3):
  for k in range(1,5):
   n=k*stride%5
   for h in hs:
    ax=axis[h]
    if ax in (a,b):ambig[stride,dotprofile(h,M,k*stride,(k-1)*stride)].add(ax==(b if n%2 else a))
assert len(ambig)==8 and all(len(labels)==2 for labels in ambig.values())
print('all 8 consecutive-slice distance-profile classes ambiguous for residue selection')
# Check all source positions, all 30 phase masks, both strides, all 
# 6 arithmetic lane pairs and all 5 elapsed boundaries (arrival is n=0).
stats=Counter();family=Counter();residue=Counter()
for M in masks:
 a,b=fixed(M);H=sorted(M)
 for mode,stride in [('native',1),('shadow',3)]:
  for p in range(120):
   for k in range(1,6):
    prev=[mul(p,qpow(h,stride*(k-1))) for h in H]
    cur=[mul(p,qpow(h,stride*k)) for h in H]
    # All four actual incoming steps identify the mask independently of source.
    Mlocal=frozenset(native_direction(mul(inv[u],U)) for u,U in zip(prev,cur))
    assert Mlocal==M
    n=stride*k%5
    for i,j in itertools.combinations(range(4),2):
     assert decode_two(prev[i],prev[j],cur[i],cur[j])==n
     assert decode_two(prev[j],prev[i],cur[j],cur[i])==n
     stats[mode,k]+=2
    al,bl=fixed(Mlocal)
    if n:
     chosen=bl if n%2 else al
     assert chosen==(b if n%2 else a)
     cat='near' if n in (1,4) else 'dual'
     family[mode,k,cat]+=1
     # The two missing axes can be decoded from their actual incoming steps,
     # even when their lane polarity is chosen independently.
     for ha,hb in itertools.product([h for h in hs if axis[h]==a],[h for h in hs if axis[h]==b]):
      rdir=[native_direction(mul(inv[mul(p,qpow(h,stride*(k-1)))],mul(p,qpow(h,stride*k)))) for h in [ha,hb]]
      assert {axis[h] for h in rdir}=={a,b}
      assert sum(axis[h]==chosen for h in rdir)==1
      residue[mode,k]+=1
    else:
     assert len(set(cur))==1 and len(set(prev))==4
     family[mode,k,'arrival']+=1
print('oriented two-lane readout checks (both pair orders):',sum(stats.values()),stats)
print('phase family from local orientation:',family)
print('residue polarity choices:',sum(residue.values()),residue)
assert sum(stats.values())==432000 and sum(residue.values())==115200
print('PASS: source-free local recognition of phase, residue and arrival on all 240 directed antipodal carrier diamonds and 30 masks.')
# The state is a relative group element, with a two-sided update rule.
relative_periods=Counter();pattern=Counter();shapes=Counter()
for h,j in itertools.permutations(hs,2):
 if axis[h]==axis[j]:continue
 R=[mul(inv[qpow(h,n)],qpow(j,n)) for n in range(5)]
 assert len(set(map(proj,R)))==5
 for stride in (1,3):
  g,s=qpow(h,stride),qpow(j,stride)
  walk=[e]
  for k in range(1,6):walk.append(mul(mul(inv[g],walk[-1]),s))
  assert walk[-1]==e and len(set(walk[:-1]))==5
  assert all(proj(x)==proj(R[(stride*k)%5]) for k,x in enumerate(walk))
  relative_periods[stride,5]+=1
  # transition as direct relational comparison, no reference to absolute q:
  for k in range(5):
   assert mul(mul(inv[g],walk[k]),s)==walk[k+1]
 pattern[dot(h,j),tuple(dot(e,x) for x in R)]+=1
print('source-free two-sided relative holonomies',relative_periods)
print('relative clock scalar fingerprints by direction-pair dot:',pattern)
print('single-lane no-go: an incoming edge (u,u*g) translates to (p,p*g) at any tick, so one edge alone cannot distinguish position.')
print('PASS: two-sided relation advances by its native direction pair and closes at five; no absolute address register needed.')

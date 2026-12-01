#!/usr/bin/env python3
"""Diamond interior-slice cumulative observation and H5 residue completion.
Requires SymPy and IAM_diamond_holonomy_verify.py in the same directory.
This is an observation/frame-transfer certificate, NOT a proof of autonomous
local physical propagation. All channel contributions share a common input.
Endpoint frame I is an explicitly normalized common contribution (raw 4I).
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_diamond_holonomy_verify import *
import sympy as sy
B=sy.Matrix.vstack(sy.eye(5),-sy.ones(1,5))
# existing M convention rows i-> destination of conjugation (transpose column perm)
def P(h):
 p=[axes.index(frozenset(conj(h,x) for x in S)) for S in axes]
 return sy.Matrix(6,6,lambda i,j:int(p[i]==j))
def D(M,k):
 return sum((P(qpow(h,k)) for h in M),sy.zeros(6))
def fixed_and_bridge(M):
 hk=next((h,k) for h,k in itertools.combinations(M,2) if frozenset({h,k}|(nat[h]&nat[k]&set(hs)))==M)
 r=next(g for g in range(120) if conj(g,hk[0])==hk[1] and conj(g,hk[1])==hk[0])
 fixed={i for i,S in enumerate(axes) if frozenset(conj(r,x) for x in S)==S}
 d=D(M,1);mp={}
 for i,j in itertools.combinations(range(6),2):
  p=d[:,i]-d[:,j]
  if sum(map(abs,p))==2:
   mp[i]=list(p).index(1);mp[j]=list(p).index(-1)
 assert len(mp)==3
 i=next(iter(fixed&set(mp)));j=next(iter(fixed-set(mp)))
 return i,j,mp
def complete(Y,i,j):
 Y=Y.copy();Y[i,:]=-B[j,:];Y[j,:]=-sum((Y[k,:] for k in range(6) if k!=j),sy.zeros(1,5))
 return Y[:5,:]
for k in range(6):
 raw=Counter();sew=Counter();swap=Counter();joint=Counter()
 for M in masks:
  i,j,mp=fixed_and_bridge(M);Y=D(M,k)*B
  raw[(Y[:5,:].rank(),Y[:5,:].det())]+=1
  sew[complete(Y,i,j).det()]+=1;swap[complete(Y,j,i).det()]+=1
  good=0
  for R in itertools.combinations(range(6),4):
   Z=sy.Matrix.vstack(Y[list(R),:],-B[j,:])
   if abs(Z.det())==1:good+=1
  joint[good]+=1
 expected=[(5,1024,256,256),(5,4,1,-3),(4,0,-1,-1),(4,0,-1,-1),(5,4,-3,1),(5,1024,256,256)][k]
 assert raw=={expected[:2]:30} and sew=={expected[2]:30} and swap=={expected[3]:30}
 print(k,'raw',raw,'sew',sew,'swap',swap,'unit row combos',joint)
print('Root routes by slice and completion orientation')
for k in range(1,5):
 stats=Counter()
 for M in masks:
  i,j,mp=fixed_and_bridge(M);Y=D(M,k)*B
  ra=complete(Y,i,j);rb=complete(Y,j,i)
  rawroots=keepa=keepb=0
  for a,b in itertools.permutations(range(6),2):
   x=sy.eye(6)[:,a]-sy.eye(6)[:,b]
   y=Y*x[:5,:]
   if sorted(y)==[-1,0,0,0,0,1]:
    rawroots+=1;keepa+=int(ra*x[:5,:]==y[:5,:]);keepb+=int(rb*x[:5,:]==y[:5,:])
  stats[rawroots,keepa,keepb]+=1
 assert stats=={[(6,6,2),(10,6,10),(10,10,6),(6,2,6)][k-1]:30}
 print(k,stats)
# Canonical completion of the four interior slices, alternating residue roles.
T={}
for M in masks:
 i,j,mp=fixed_and_bridge(M)
 T[M]={0:sy.eye(5),5:sy.eye(5)}
 for k in range(1,5):
  a,b=(i,j) if k%2 else (j,i)
  T[M][k]=complete(D(M,k)*B,a,b)
  # Both possible fixed axes are native H5 residue channels.
  for ax in (a,b):
   h=next(h for h in hs if axis[h]==ax)
   todo=set(hs);rings=[]
   while todo:
    x=min(todo);O={x};y=conj(h,x)
    while y!=x:O.add(y);y=conj(h,y)
    todo-=O
    if len(O)==5:rings.append(O)
   assert len(rings)==2
   for R in rings:assert (D(R,1)*B)[ax,:]==-B[ax,:]
  for a0,b0 in itertools.permutations(range(6),2):
   x=sy.eye(6)[:,a0]-sy.eye(6)[:,b0]
   y=D(M,k)*B*x[:5,:]
   if sorted(y)==[-1,0,0,0,0,1]:assert T[M][k]*x[:5,:]==y[:5,:]
  assert abs(T[M][k].det())==1
print('all 120 interior completed observations exact integer isomorphisms; all 960 signed-root routes retained')
for M in masks:
 assert D(M,0)*B==4*B and D(M,5)*B==4*B
# Compare induced frame-transfer maps along the diamond, not assumed to be physical local operations.
known=[T[M][1] for M in masks]
ki=[K.inv() for K in known]
def check_order(order,label):
 print(label,'order',order)
 for n,(a,b) in enumerate(zip(order,order[1:]),1):
  stats=Counter()
  for M in masks:
   U=T[M][b]*T[M][a].inv()
   assert all(x.q==1 for x in U) and abs(U.det())==1
   stats[(int(U.det()),int(max(map(abs,U))),U in known,U in ki)]+=1
  print('transfer',n,a,b,stats)
 for M in masks:
  prod=sy.eye(5)
  for a,b in zip(order,order[1:]):prod=T[M][b]*T[M][a].inv()*prod
  assert prod==sy.eye(5)
 print('endpoint normalized completed-frame transfer telescopes to identity')
check_order([0,1,2,3,4,5],'native')
check_order([0,3,1,4,2,5],'shadow')
# Are opposite completions actually inverses?
print('time reversal T4=T1 inverse',sum(T[M][4]==T[M][1].inv() for M in masks))
print('time reversal T3=T2 inverse',sum(T[M][3]==T[M][2].inv() for M in masks))
for k in range(1,5):
 print('T',k,'6-axis signed global permutation',Counter(tuple(s for s in (-1,1) if {tuple((B*T[M][k])[i,:]) for i in range(6)}=={tuple(s*B[i,:]) for i in range(6)}) for M in masks))

print('PASS: all slice rank, determinant, residue, root-preservation and frame-transfer assertions')

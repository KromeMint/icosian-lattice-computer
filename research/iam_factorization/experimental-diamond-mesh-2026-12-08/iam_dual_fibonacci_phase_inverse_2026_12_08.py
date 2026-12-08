#!/usr/bin/env python3
"""Blind inverse of the actual two-seed Fibonacci recurrence at prime scales.
The conjugate embedding is not counted as independent information. Unit seed
determinant is a precondition. Generic prime-order collision work remains.
"""
from math import gcd,lcm
from random import Random
from pathlib import Path
from time import perf_counter
import json,sys
from sympy import factorint
from iam_large_prime_field_stress_2026_12_08 import GF,certify
from iam_prime_curve_phase_inverse_2026_12_08 import merge
D=Path(__file__).resolve().parent

class Multiplicative:
 def __init__(self,p,root):
  self.p=p;self.root=root;self.F=GF(p,root)
 def mul(self,x,y):return x*y%self.p if self.root is not None else self.F.m(x,y)
 def pow(self,x,k):return pow(x,k,self.p) if self.root is not None else self.F.pow(x,k)

def order(G,b,m):
 assert G.pow(b,m)==1
 for q in factorint(m):
  while m%q==0 and G.pow(b,m//q)==1:m//=q
 assert G.pow(b,m)==1 and all(G.pow(b,m//q)!=1 for q in factorint(m))
 return m

def digit_log(G,b,H,q,rng,cap):
 if H==1:return 0,0
 if H==b:return 1,0
 if q<=31:
  x=1
  for k in range(q):
   if x==H:return k,k
   x=G.mul(x,b)
  raise AssertionError('not a subgroup point')
 steps=0
 while steps<cap:
  lanes=[]
  for _ in range(30):
   a,c=rng.randrange(q),rng.randrange(q)
   lanes.append((G.mul(G.pow(b,a),G.pow(H,c)),a,c))
  def move(S):
   x,a,c=S;j=(x^(x>>32)^(x>>64))%30;y,d,e=lanes[j]
   return G.mul(x,y),(a+d)%q,(c+e)%q
  a,c=rng.randrange(q),rng.randrange(q)
  S=(G.mul(G.pow(b,a),G.pow(H,c)),a,c);T=move(S);steps+=1;power=lam=1
  while S[0]!=T[0] and steps<cap:
   if lam==power:S=T;power*=2;lam=0
   T=move(T);steps+=1;lam+=1
  if S[0]!=T[0]:break
  den=(T[2]-S[2])%q
  if den:
   k=(S[1]-T[1])*pow(den,-1,q)%q
   assert G.pow(b,k)==H
   return k,steps
 return None,steps

def invert_unit(G,b,H,m,rng,cap=30000000):
 a,M=0,1;details=[]
 for q,e in factorint(m).items():
  u=q**e;c=m//u;g=G.pow(b,c);h=G.pow(H,c);base=G.pow(g,u//q);k=0
  assert G.pow(g,u)==1 and base!=1 and G.pow(base,q)==1
  steps=0;digits=0
  for j in range(e):
   z=G.pow(G.mul(h,G.pow(g,-k)),q**(e-1-j))
   d,w=digit_log(G,base,z,q,rng,cap);steps+=w
   if d is None:break
   k+=d*q**j;digits+=1
  if digits==e:assert G.pow(g,k)==h
  a,M=merge(a,M,k,q**digits)
  details.append(dict(prime=q,e=e,digits=digits,steps=steps))
 return a,M,details

def fib_pair(n,p):
 a,b=0,1
 for bit in bin(n)[2:]:
  c=a*(2*b-a)%p;d=(a*a+b*b)%p
  a,b=(d,(c+d)%p) if bit=='1' else (c,d)
 return a,b

def forward(p,u,v,n):
 b,c=fib_pair(n,p);a=(c-b)%p
 return ((a*u+b*v)%p,(b*u+(a+b)*v)%p)

def decode(p,u,v,U,V):
 d=(u*u+u*v-v*v)%p
 if d==0:raise ValueError('nonunit two-seed determinant')
 iv=pow(d,-1,p)
 return (((u+v)*U-v*V)*iv%p,(u*V-v*U)*iv%p)

def prepare(all_scales=False):
 files=('large_prime_field_counts.jsonl','large_prime_field_counts_extended.jsonl','large_prime_field_counts_80.jsonl') if all_scales else ('large_prime_field_counts_extended.jsonl','large_prime_field_counts_80.jsonl')
 R=[json.loads(l) for f in files for l in (D/f).read_text().splitlines()]
 out=[]
 for row in R:
  if row['event']!='prime_certificate':continue
  p=row['certificate']['p'];kind=row['kind'];assert certify(row['certificate'])
  if not all_scales and (kind,p.bit_length()) not in [('split',72),('split',80),('inert',40)]:continue
  if kind=='split':
   roots=[r['root'] for r in R if r['event']=='curve_order' and r['p']==p]
   options=[(order(Multiplicative(p,r),r,p-1),r) for r in roots]
   m,r=min(options);period=lcm(m,2)
   assert GF(p).pow(p,period)==1
   assert all(GF(p).pow(p,period//q)!=1 for q in factorint(period))
   out.append((p,kind,r,m,period))
  else:
   m=order(Multiplicative(p,None),p,2*(p+1));assert GF(p).pow(p,p+1)==p-1
   out.append((p,kind,None,m,m))
 return out

def recover(prepared,observations,clock,seed):
 rng=Random(seed);a,M=clock,30;rows=[]
 for (p,kind,r,m,period),(u,v,U,V) in zip(prepared,observations):
  f=GF(p);A,B=decode(p,u,v,U,V);w=A+B*p
  norm=f.norm(w);assert norm in (1,p-1);parity=int(norm==p-1)
  G=Multiplicative(p,r);g=p if r is None else r
  H=w if r is None else (A+B*r)%p
  assert G.pow(H,m)==1
  t=perf_counter();z,n,details=invert_unit(G,g,H,m,rng)
  a,M=merge(a,M,z,n);a,M=merge(a,M,parity,2)
  if n==m:
   phase,L=merge(z,m,parity,2);assert L==period and f.pow(p,phase)==w
  rows.append(dict(p=p,kind=kind,root=r,base_order=m,period=period,base_order_factors=factorint(m),
                   period_factors=factorint(period),coefficients=[A,B],norm=norm,recovered=z,recovered_modulus=n,
                   seconds=perf_counter()-t,components=details))
 return a,M,rows

if __name__=='__main__':
 all_scales='--all' in sys.argv
 prepared=prepare(all_scales);assert len(prepared)==(14 if all_scales else 3)
 T=lcm(30,*[x[-1] for x in prepared]);rng=Random(144812027 if all_scales else 144812026)
 n=rng.randrange(T);observations=[]
 for p,kind,r,m,period in prepared:
  f=GF(p)
  while True:
   u,v=rng.randrange(p),rng.randrange(p)
   if u!=v and f.norm(u+v*p)!=0:break
  U,V=forward(p,u,v,n);observations.append((u,v,U,V))
 # The recovering routine never receives n; only field seeds, states, clock phase.
 t=perf_counter();a,M,rows=recover(prepared,observations,n%30,381268120)
 assert T%M==0 and a==n%M
 if M==T:assert all(forward(p,u,v,a)==(U,V) for (p,kind,r,m,period),(u,v,U,V) in zip(prepared,observations))
 # Explicit singular seed control at each split embedding.
 for p,kind,r,m,period in prepared:
  if kind=='split':
   u,v=(-r)%p,1
   try:decode(p,u,v,*forward(p,u,v,n))
   except ValueError:pass
   else:raise AssertionError('singular seed accepted')
 print(json.dumps(dict(event='dual_fib_inverse',period=T,period_bits=T.bit_length(),hidden_tick=n,hidden_bits=n.bit_length(),h30=n%30,
   observations=observations,recovered=a,recovered_modulus=M,full=M==T,ambiguity=T//M,route_points=30,rows=rows,wall=perf_counter()-t)),flush=True)

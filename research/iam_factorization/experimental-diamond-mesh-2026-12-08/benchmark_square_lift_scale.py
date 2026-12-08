"""Matched denominator sensitivity plus fresh blind holdouts. N-only chart selection."""
from random import Random
from sympy import nextprime,isprime
from math import isqrt
from pathlib import Path
import json,subprocess,time,sys
from benchmark_overlap_join import case
P=Path(__file__).resolve().parent
def fresh(bits,k):
 rng=Random(880931+bits*3721+k)
 while True:
  p,q=sorted(int(nextprime(rng.randrange(2**(bits//2-1),2**(bits//2)))) for _ in range(2))
  if (p*q).bit_length()==bits and p!=q and q<2*p:return p,q
def run(bits,k,p,q,offset,kind):
 N=p*q;lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
 a,s=1,1
 while s*s<=qhi:a,s=s,a+s
 for _ in range(offset):a,s=s,a+s
 st=time.perf_counter()
 r=subprocess.run([str(P/'fibonacci_square_lift_scaled'),str(N),str(s)],capture_output=True,text=True)
 z=r.stdout.split();assert r.returncode==0 and z[0]=='FACTOR' and int(z[1]) in (p,q),(r.stdout,r.stderr)
 assert p*q==N and isprime(p) and isprime(q)
 row=dict(bits=bits,case=k,kind=kind,offset=offset,N=str(N),s=s,factor=z[1],cofactor=str(N//int(z[1])),wall=time.perf_counter()-st)
 for i in range(2,len(z),2):row[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
 print(json.dumps(row),flush=True)
if sys.argv[1]=='scale':
 for bits in [64,72,80]:
  for k in range(2 if bits<=72 else 1):
   p,q=case(bits,k)
   for off in [0,1,2,3,4]:run(bits,k,p,q,off,'matched')
elif sys.argv[1]=='fresh':
 for bits in [80,84,88,92]:
  for k in range(2 if bits<=88 else 1):
   p,q=fresh(bits,k)
   # The scale is chosen from N and the predeclared width schedule only,
   # not the unknown factor locations. Offset 2 is fixed before holdouts.
   run(bits,k,p,q,2,'fresh')
elif sys.argv[1]=='high':
 for bits in (96,100):
  p,q=fresh(bits,0);run(bits,0,p,q,2,'fresh-high')
else:raise ValueError('expected scale, fresh, or high')

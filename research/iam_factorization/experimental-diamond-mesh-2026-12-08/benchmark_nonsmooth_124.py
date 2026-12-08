"""Deliberately nonsmooth screening; solver only gets N and scale.
Screen p±1 for a prime divisor >=2^35 and require q/p >= 1.15.
This is not a claim of hardness against all factoring algorithms."""
from random import Random
from sympy import nextprime,factorint,isprime
from math import isqrt
from pathlib import Path
import subprocess,json,time
rng=Random(82124675);tries=0
def generate():
 global tries
 while True:
  tries+=1
  p=int(nextprime(rng.randrange(1<<61,1<<62)))
  if p.bit_length()!=62:continue
  fm=factorint(p-1);fp=factorint(p+1)
  if min(max(fm),max(fp))>=1<<35:return p,max(fm),max(fp)
while True:
 parts=sorted([generate(),generate()])
 (p,pm,pp),(q,qm,qp)=parts;N=p*q
 if N.bit_length()==124 and 100*q>=115*p and q<2*p:break
lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
assert s*s>N//lo and s<=3000000000
print(json.dumps(dict(event="fixture",N=str(N),s=s,bits=124,criteria="both factors p±1 contain prime >=2^35, q/p >= 1.15",candidates=tries)),flush=True)
t=time.monotonic()
try:
 r=subprocess.run([str(Path(__file__).resolve().parent/'fibonacci_direction_projection'),str(N),str(s),'8'],capture_output=True,text=True,check=True,timeout=300)
 z=r.stdout.split();rec=dict(event='result',bits=124,N=str(N),s=s,status=z[0],wall=time.monotonic()-t)
 if z[0]=='FACTOR':
  d=int(z[1]);assert d in (p,q) and d*(N//d)==N and isprime(d) and isprime(N//d)
  rec.update(factor=str(d),cofactor=str(N//d))
 for i in range(2,len(z),2):rec[z[i]]=float(z[i+1]) if z[i] in ('sec','setup') else int(z[i+1])
except subprocess.TimeoutExpired:rec=dict(event='result',bits=124,N=str(N),s=s,status='TIMEOUT',wall=time.monotonic()-t)
print(json.dumps(rec),flush=True)
print(json.dumps(dict(event='postcheck',p=str(p),q=str(q),largest_p_minus_1=pm,largest_p_plus_1=pp,largest_q_minus_1=qm,largest_q_plus_1=qp)),flush=True)

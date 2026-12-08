"""Offset GMP/sanitizer tests and wider prime squares. No oracle in blind runs."""
from benchmark_discriminant_wheels import fresh
from sympy import nextprime,isprime
from math import isqrt
from random import Random
from pathlib import Path
import subprocess,json,os
P=Path(__file__).resolve().parent
for bits in (126,128,132,134):
 p,q=fresh(bits,3);N=p*q;lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
 if s>1<<34:continue
 ymax=isqrt(17*((924*s+99)//100)//64)
 for y in (1,ymax//3,2*ymax//3,ymax-5):
  r=subprocess.run([str(P/'fibonacci_direction_wider_offset_audit'),str(N),str(s),'1'],env={**os.environ,'AUDIT_Y_START':str(y)},capture_output=True,text=True,check=True)
  print(json.dumps(dict(kind='audit',bits=bits,N=str(N),s=s,ss_bits=(s*s).bit_length(),y_offset=y,output=r.stdout.strip())),flush=True)
rng=Random(183624)
for bits in (128,132,134):
 while True:
  p=int(nextprime(rng.randrange(1<<(bits//2-1),1<<(bits//2))))
  if (p*p).bit_length()==bits:break
 N=p*p;lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
 r=subprocess.run([str(P/'fibonacci_direction_wider'),str(N),str(s),'8'],capture_output=True,text=True,check=True,timeout=45)
 z=r.stdout.split();assert z[0]=='FACTOR' and int(z[1])==p and isprime(p)
 print(json.dumps(dict(kind='square',bits=bits,N=str(N),s=s,p=str(p),ss_bits=(s*s).bit_length(),output=r.stdout.strip())),flush=True)

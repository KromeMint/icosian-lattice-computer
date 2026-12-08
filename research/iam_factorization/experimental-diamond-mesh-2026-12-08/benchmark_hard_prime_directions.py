"""New independently generated semiprimes; N-only scale selection and solver."""
from benchmark_discriminant_wheels import fresh
from math import isqrt
from sympy import nextprime,isprime,factorint
from pathlib import Path
import subprocess,time,json,sys
P=Path(__file__).resolve().parent
# Prime scale immediately above the existing exact geometry guard, independent
# of the factors. This is a control against the discrete Fibonacci scale.
for bits in map(int,sys.argv[1:] or [108,112,116,120,124]):
 p,q=fresh(bits,2);N=p*q
 lo=isqrt(N//2)+(2*isqrt(N//2)**2<N)
 s=int(nextprime(isqrt(N//lo)))
 assert s*s>N//lo and s<lo and s<=3000000000 and isprime(s)
 print(json.dumps(dict(event="fixture",bits=bits,N=str(N),s=s,scale="first prime above sqrt(qhi)",seed=2)),flush=True)
 t=time.monotonic();engine="fibonacci_direction_projection"
 try:
  r=subprocess.run([str(P/engine),str(N),str(s),'8'],capture_output=True,text=True,check=True,timeout=240)
  z=r.stdout.split()
  rec=dict(event="result",engine=engine,bits=bits,N=str(N),s=s,threads=8,wall=time.monotonic()-t,status=z[0])
  if z[0]=='FACTOR':
   d=int(z[1]);assert d in (p,q) and d*(N//d)==N and isprime(d) and isprime(N//d)
   rec.update(factor=str(d),cofactor=str(N//d))
  for i in range(2,len(z),2):rec[z[i]]=float(z[i+1]) if z[i] in ('sec','setup') else int(z[i+1])
 except subprocess.TimeoutExpired:
  rec=dict(event="result",engine=engine,bits=bits,N=str(N),s=s,threads=8,wall=time.monotonic()-t,status="TIMEOUT")
 print(json.dumps(rec),flush=True)
 # Post-run diagnostic, never supplied to the solver or used for selecting N.
 print(json.dumps(dict(event="postcheck",bits=bits,p=str(p),q=str(q),gap=str(q-p),
    largest_p_minus_1=max(factorint(p-1)),largest_q_minus_1=max(factorint(q-1)),
    largest_p_plus_1=max(factorint(p+1)),largest_q_plus_1=max(factorint(q+1)))),flush=True)

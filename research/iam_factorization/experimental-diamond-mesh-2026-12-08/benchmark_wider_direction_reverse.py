"""Independent reverse-y replay of the same 126-bit input; N and s only."""
from benchmark_discriminant_wheels import fresh
from sympy import nextprime
from math import isqrt
import subprocess,time,json
from pathlib import Path
P=Path(__file__).resolve().parent
p,q=fresh(126,3);N=p*q;lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
t=time.monotonic()
try:
 r=subprocess.run([str(P/'fibonacci_direction_wider_reverse'),str(N),str(s),'4'],capture_output=True,text=True,check=True,timeout=360)
 z=r.stdout.split();rec=dict(bits=126,N=str(N),s=s,order='reverse_y',threads=4,wall=time.monotonic()-t,status=z[0],output=r.stdout.strip())
 if z[0]=='FACTOR':
  d=int(z[1]);assert d in (p,q) and N%d==0;rec.update(factor=str(d),cofactor=str(N//d))
except subprocess.TimeoutExpired:rec=dict(bits=126,N=str(N),s=s,order='reverse_y',threads=4,wall=time.monotonic()-t,status='TIMEOUT')
print(json.dumps(rec),flush=True)

"""Fresh balanced factors, seed index 3. The wide engine sees only N,s,threads."""
from benchmark_discriminant_wheels import fresh
from sympy import nextprime
from math import isqrt
from pathlib import Path
import subprocess,time,json,sys
P=Path(__file__).resolve().parent
for bits in map(int,sys.argv[1:] or [126,128]):
 p,q=fresh(bits,3);N=p*q
 lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
 assert s*s>N//lo and s<=1<<34
 print(json.dumps(dict(event='fixture',bits=bits,N=str(N),s=s,ss_bits=(s*s).bit_length(),seed=3)),flush=True)
 t=time.monotonic()
 try:
  r=subprocess.run([str(P/'fibonacci_direction_wider'),str(N),str(s),'8'],capture_output=True,text=True,check=True,timeout=600)
  z=r.stdout.split();rec=dict(event='result',bits=bits,N=str(N),s=s,status=z[0],wall=time.monotonic()-t)
  if z[0]=='FACTOR':
   d=int(z[1]);assert d in (p,q) and N%d==0;rec.update(factor=str(d),cofactor=str(N//d))
  for i in range(2,len(z),2):rec[z[i]]=float(z[i+1]) if z[i] in ('sec','setup') else int(z[i+1])
 except subprocess.TimeoutExpired:
  rec=dict(event='result',bits=bits,N=str(N),s=s,status='TIMEOUT',wall=time.monotonic()-t)
 print(json.dumps(rec),flush=True)
 print(json.dumps(dict(event='postcheck',bits=bits,p=str(p),q=str(q),gap=str(q-p))),flush=True)

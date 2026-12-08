"""Complete direction-ellipse scans, prime and square controls."""
from sympy import isprime,nextprime
from random import Random
from math import isqrt
import subprocess,time,json
from pathlib import Path
rng=Random(944226)
P=Path(__file__).resolve().parent
for bits in (64,72,80,88,96,104):
    for kind in ('prime','square'):
        while True:
            p=int(nextprime(rng.randrange(1<<(bits-1 if kind=='prime' else bits//2-1),1<<(bits if kind=='prime' else bits//2))))
            N=p if kind=='prime' else p*p
            if N.bit_length()==bits:break
        lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);s=int(nextprime(isqrt(N//lo)))
        t=time.monotonic();r=subprocess.run([str(P/'fibonacci_direction_projection'),str(N),str(s),'8'],capture_output=True,text=True,check=True)
        parts=r.stdout.split();assert (kind=='prime' and parts[0]=='UNKNOWN') or (kind=='square' and parts[0]=='FACTOR' and int(parts[1])==p)
        d=dict(kind=kind,bits=bits,N=str(N),s=s,status=parts[0],returned=parts[1],wall=time.monotonic()-t,prime=str(p))
        for i in range(2,len(parts),2):d[parts[i]]=float(parts[i+1]) if parts[i] in ('sec','setup') else int(parts[i+1])
        print(json.dumps(d),flush=True)

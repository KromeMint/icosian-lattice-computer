"""Revisit the earlier matched 256-bit fixture with new sparse closure (N-only solver)."""
import json,math,time,subprocess,sys
from pathlib import Path
from sympy import isprime
P=Path(__file__).resolve().parent
N=91141801394037795707729180007166492276087742672266179984451922493919393579807
args=['1','800000','262144','24','2500000','1','4','8']
engine=sys.argv[1] if len(sys.argv)>1 else 'dual_wedge_sparse'
start=time.perf_counter()
with (P/f'{engine}_256_revisit.stderr.log').open('w') as log:
    r=subprocess.run([str(P/engine),str(N),*args],stdout=subprocess.PIPE,stderr=log,text=True)
z=next(l.split() for l in r.stdout.splitlines() if l.startswith('RESULT '));d=int(z[2]);assert r.returncode==0 and z[1]=='FACTOR' and 1<d<N and N%d==0 and isprime(d) and isprime(N//d)
w=next(l.split() for l in r.stdout.splitlines() if l.startswith('WITNESS '));x,y,g=map(int,w[1:4]);assert (x*x-y*y)%N==0 and d==g and d in (math.gcd(x-y,N),math.gcd(x+y,N))
rows=dict(width=256,N=str(N),config=args,executable=engine,factor=str(d),cofactor=str(N//d),engine=float(z[3]),wall=time.perf_counter()-start,stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)},output=r.stdout)
print(json.dumps(rows),flush=True)
(P/f'{engine}_256_revisit.json').write_text(json.dumps(rows,indent=2)+'\n')

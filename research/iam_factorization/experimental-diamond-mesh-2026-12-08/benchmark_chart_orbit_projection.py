"""Matched and fresh N-only tests. Pair generation is outside the solver."""
from benchmark_discriminant_wheels import fresh
from sympy import isprime
from pathlib import Path
import subprocess,json,time,sys
P=Path(__file__).resolve().parent
mode=sys.argv[1]
if mode=='fresh':
    p,q=fresh(112,1);N=p*q;s=433494437
elif mode=='matched':
    N=745720648170619433416686515192519801;s=1134903170
elif mode=='matched108':
    N=241405684499497961147117463553673;s=433494437
else:raise ValueError(mode)
for e in sys.argv[2:]:
    start=time.monotonic()
    r=subprocess.run([str(P/e),str(N),str(s),'8'],capture_output=True,text=True,check=True)
    z=r.stdout.split();d=int(z[1])
    assert z[0]=='FACTOR' and 1<d<N and N%d==0 and isprime(d) and isprime(N//d),r.stdout
    if mode=='fresh':assert d in (p,q)
    row=dict(engine=e,bits=N.bit_length(),kind=mode,N=str(N),s=s,factor=str(d),cofactor=str(N//d),threads=8,wall=time.monotonic()-start)
    for i in range(2,len(z),2):row[z[i]]=float(z[i+1]) if z[i] in ('sec','setup') else int(z[i+1])
    print(json.dumps(row),flush=True)

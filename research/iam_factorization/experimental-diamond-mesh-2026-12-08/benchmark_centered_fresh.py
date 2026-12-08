"""Fixed-seed independent balanced semiprimes. Only N, s and worker count supplied."""
from benchmark_discriminant_wheels import fresh,P
from math import isqrt
from sympy import isprime
import json,subprocess,time,sys
for bits in map(int,sys.argv[2:]):
    p,q=fresh(bits,0);N=p*q
    lo=isqrt(N//2)+(2*isqrt(N//2)**2<N)
    a,s=1,1
    while s*s<=N//lo:a,s=s,a+s
    assert s<=3000000000
    st=time.monotonic()
    r=subprocess.run([str(P/sys.argv[1]),str(N),str(s),'8'],capture_output=True,text=True,check=True)
    z=r.stdout.split();d=int(z[1])
    assert z[0]=='FACTOR' and d in (p,q) and d*(N//d)==N and isprime(d) and isprime(N//d)
    rec=dict(engine=sys.argv[1],bits=bits,N=str(N),s=s,factor=str(d),cofactor=str(N//d),threads=8,wall=time.monotonic()-st)
    for i in range(2,len(z),2):rec[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
    print(json.dumps(rec),flush=True)

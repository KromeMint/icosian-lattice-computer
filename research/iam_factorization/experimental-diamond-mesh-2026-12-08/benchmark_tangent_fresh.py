"""New independent random balanced semiprimes; solver receives only N, s, threads."""
from benchmark_discriminant_wheels import fresh,P
from math import isqrt
def choose(N,cap=1140000000):
    lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
    a,s=1,1
    while s*s<=qhi:a,s=s,a+s
    for _ in range(2):
        if a+s>cap:break
        a,s=s,a+s
    assert s<=cap
    return s
from sympy import isprime
import json,subprocess,time,sys
for bits in map(int,sys.argv[2:]):
    p,q=fresh(bits,0)
    N=p*q;engine=sys.argv[1]
    if bits<=112:
        from benchmark_discriminant_wheels import choose as old_choose
        s=old_choose(N)
    elif bits<=116:s=choose(N,cap=1<<30)
    else:s=choose(N)
    start=time.perf_counter()
    r=subprocess.run([str(P/engine),str(N),str(s),'8'],capture_output=True,text=True)
    z=r.stdout.split()
    assert r.returncode==0 and z[0]=='FACTOR',(r.stdout,r.stderr)
    d=int(z[1]);assert d in (p,q) and N%d==0 and isprime(d) and isprime(N//d)
    rec=dict(engine=engine,bits=bits,N=str(N),s=s,factor=str(d),cofactor=str(N//d),threads=8,wall=time.perf_counter()-start)
    for i in range(2,len(z),2):rec[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
    print(json.dumps(rec),flush=True)

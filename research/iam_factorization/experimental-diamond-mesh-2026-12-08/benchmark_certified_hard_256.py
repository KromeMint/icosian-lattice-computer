"""Certified synthetic 256-bit challenge with large factors in both p±1.
The wide engine receives only N and the existing configuration. The direct
direction engine is not used; keep the two capability records separate.
"""
from iam_large_prime_field_stress_2026_12_08 import prime_certificate,certify
from sympy import isprime
from random import Random
from math import gcd
from pathlib import Path
from time import monotonic
import json,subprocess
rng=Random(681208256)
P=Path(__file__).resolve().parent
ENGINE_DIR=P/'prime_relation' if (P/'prime_relation'/'fused_16384').exists() else P
def make():
    while True:
        rc=prime_certificate(69,rng);tc=prime_certificate(46,rng)
        r,t=rc['p'],tc['p'];m=2*r*t
        b=1+2*r*((-2)*pow(2*r,-1,t)%t)
        lo=((1<<127)-b+m-1)//m;hi=((1<<128)-1-b)//m
        for _ in range(2000):
            p=b+m*rng.randint(lo,hi)
            assert p.bit_length()==128 and (p-1)%r==0 and (p+1)%t==0
            if not isprime(p):continue
            a=next(a for a in range(2,128) if pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//r,p)-1,p)==1)
            c={'p':p,'q':rc,'witness':a}
            assert certify(c) and certify(tc)
            return c,tc
while True:
    a,b=sorted([make(),make()],key=lambda x:x[0]['p'])
    p,q=a[0]['p'],b[0]['p'];N=p*q
    if N.bit_length()==256 and 100*q>=115*p and q<2*p:break
config=['31','500000','131072','24','2500000','1','4','8']
print(json.dumps(dict(event='fixture',N=str(N),bits=256,configuration=config,criteria='128-bit certified primes with 69-bit prime divisor of p-1 and 46-bit prime divisor of p+1; q/p >=1.15')),flush=True)
start=monotonic()
with open(ENGINE_DIR/'certified_hard_256.stderr.log','w') as err:
    try:
        r=subprocess.run([str(ENGINE_DIR/'fused_16384'),str(N),*config],stdout=subprocess.PIPE,stderr=err,text=True,check=True,timeout=300)
        z=next(l.split() for l in r.stdout.splitlines() if l.startswith('RESULT '))
        d=int(z[2]);w=next(l.split() for l in r.stdout.splitlines() if l.startswith('WITNESS '));x,y,g=map(int,w[1:4])
        assert z[1]=='FACTOR' and d in (p,q) and N%d==0 and (x*x-y*y)%N==0 and g==d and d in (gcd(x-y,N),gcd(x+y,N))
        print(json.dumps(dict(event='result',status='FACTOR',engine='fused_16384',bits=256,N=str(N),factor=str(d),cofactor=str(N//d),seconds=float(z[3]),wall=monotonic()-start,witness=[str(x),str(y),str(g)],stats={z[i]:int(z[i+1]) for i in range(4,len(z),2)},output=r.stdout)),flush=True)
    except subprocess.TimeoutExpired:
        print(json.dumps(dict(event='result',status='TIMEOUT',wall=monotonic()-start)),flush=True)
print(json.dumps(dict(event='postcheck',p_certificate=a[0],q_certificate=b[0],p_plus1_certificate=a[1],q_plus1_certificate=b[1])),flush=True)

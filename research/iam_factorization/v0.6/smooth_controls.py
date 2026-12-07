"""Stage-one p-1 and Lucas p+1 controls. No claims about stage two or ECM."""
from math import gcd,isqrt
from time import perf_counter
from pathlib import Path
import json

def prime_powers(B):
    flags=bytearray(b'\x01')*(B+1);flags[:2]=b'\x00\x00'
    for p in range(2,isqrt(B)+1):
        if flags[p]:flags[p*p::p]=b'\x00'*((B-p*p)//p+1)
    for p in range(2,B+1):
        if flags[p]:
            z=p
            while z*p<=B:z*=p
            yield z

def lucas(P,m,N):
    a,b=2%N,P%N
    for bit in bin(m)[2:]:
        c=(a*b-P)%N
        a,b=((a*a-2)%N,c) if bit=='0' else (c,(b*b-2)%N)
    return a

def stage1(N,B,mode,bases=(2,3,5,7,11)):
    t=perf_counter();powers=tuple(prime_powers(B))
    logs=[]
    for base in bases:
        x=base%N
        if mode=='p-1':
            for z in powers:x=pow(x,z,N)
            g=gcd(x-1,N)
        elif mode=='p+1':
            # Skip degenerate parameter P=2, whose discriminant is zero.
            if base==2:continue
            for z in powers:x=lucas(x,z,N)
            g=gcd(x-2,N)
        else:raise ValueError(mode)
        logs.append(dict(base=base,gcd=g))
        if 1<g<N:return dict(status='FOUND',factors=sorted((g,N//g)),logs=logs,elapsed_s=perf_counter()-t)
    return dict(status='NO_FACTOR_STAGE1',factors=[],logs=logs,elapsed_s=perf_counter()-t)

if __name__=='__main__':
    rows=[]
    for r in json.loads(Path('blind_inputs.json').read_text()):
        for mode in ('p-1','p+1'):
            a=stage1(r['N'],100_000,mode)
            rows.append(dict(**r,mode=mode,B=100_000,**a))
            print(r['k'],r['trial'],mode,a['status'],a['logs'],flush=True)
    Path('smooth_controls.json').write_text(json.dumps(rows,indent=2)+'\n')

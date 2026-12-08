#!/usr/bin/env python3
import argparse,random,json,subprocess,time
from math import gcd,isqrt
from sympy import nextprime
from pathlib import Path
P=Path(__file__).resolve().parent
def fixture(bits,rng):
    while True:
        p,q=[int(nextprime((1<<(bits//2-1))+rng.getrandbits(bits//2-1))) for _ in range(2)];N=p*q
        if p!=q and N.bit_length()==bits and p.bit_length()==q.bit_length()==bits//2:return N,p,q

def run(N,p,q,mode,extra=()):
    cmd=[str(P/('golden_shadow_inverse' if mode in ('tiles','tiles_plus') else 'golden_shadow_navigation')),str(N),mode,*map(str,extra)]
    t=time.perf_counter();res=subprocess.run(cmd,text=True,capture_output=True,check=True);wall=time.perf_counter()-t
    a=next(x.split() for x in res.stdout.splitlines() if x.startswith('RESULT '))
    g=int(a[1]);assert g==0 or g in (p,q) and N%g==0
    if mode in ('tiles','tiles_plus'):stats=dict(sites=int(a[2]),visits=int(a[8]),passed=int(a[3]),squares=int(a[4]));wall0=float(a[5])
    else:stats={a[i]:int(a[i+1]) for i in range(3,len(a),2)};wall0=float(a[2])
    lines=res.stdout.splitlines()
    for line in lines:
        if line.startswith('ADDRESS '):
            B,D,w=map(int,line.split()[1:]);assert D==w*w and (B*B-D)%N==0 and g in (gcd(B-w,N),gcd(B+w,N))
        if line.startswith('WITNESS '):
            x,y,d,*_=map(int,line.split()[1:]);assert d==g and (x*x-y*y)%N==0 and g in (gcd(x-y,N),gcd(x+y,N))
    return dict(bits=N.bit_length(),N=N,mode=mode,factor=g,other=N//g if g else 0,wall=wall0,external=wall,extra=list(extra),stats=stats,witness=[x for x in lines if not x.startswith('RESULT ')])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--kind',choices=('square','thin','holdout'),default='square');a=ap.parse_args()
    rng=random.Random({'square':20261208931,'thin':20261208935,'holdout':20261208999}[a.kind])
    if a.kind in ('square','holdout'):
        for bits in (48,52,56,60):
            for i in range(5):
                N,p,q=fixture(bits,rng)
                for m in (('tiles','tiles_plus','flat','phase','coarse') if a.kind=='holdout' else ('tiles','flat','phase')):
                    r=run(N,p,q,m);assert r['factor'];print(json.dumps(r),flush=True)
    else:
        for bits in (48,56,64,72,80):
            N,p,q=fixture(bits,rng);B={48:1000,56:2000,64:3000,72:5000,80:8000}[bits]
            cutoff=isqrt(N)*65536
            r=run(N,p,q,'thin',(cutoff,B,32));print(json.dumps(r),flush=True)

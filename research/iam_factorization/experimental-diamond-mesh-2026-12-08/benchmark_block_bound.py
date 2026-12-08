from pathlib import Path
from random import Random
from sympy import nextprime
import subprocess,time,json,math,sys
P=Path(__file__).resolve().parent
rng=Random(671823)
for bits in (128,160,192):
    while True:
        p,q=sorted(int(nextprime(rng.randrange(3*2**(bits//2-2),2**(bits//2)))) for _ in range(2));N=p*q
        if N.bit_length()==bits and p!=q:break
    B,half={128:(10000,8192),160:(50000,16384),192:(150000,32768)}[bits]
    args=[str(N),'1',str(B),str(half),'24','100000','1','4','1']
    rows=[]
    for mode in ('dual_wedge_mesh_verified','dual_wedge_block_verified','dual_wedge_block_bound'):
        st=time.perf_counter()
        r=subprocess.run([str(P/mode),*args],capture_output=True,text=True)
        dur=time.perf_counter()-st
        assert r.returncode==0,(mode,r.stderr)
        line=next(l for l in r.stdout.splitlines() if l.startswith('RESULT '))
        ls=line.split();assert ls[1]=='FACTOR' and int(ls[2]) in (p,q)
        stats={ls[i]:int(ls[i+1]) for i in range(4,len(ls),2)}
        w=next(l.split() for l in r.stdout.splitlines() if l.startswith('WITNESS '))
        x,y,d=map(int,w[1:4]);assert (x*x-y*y)%N==0 and d in (math.gcd(x-y,N),math.gcd(x+y,N))
        profile=list(map(float,next(l.split()[1:] for l in r.stderr.splitlines() if l.startswith('PROFILE '))))
        row=dict(bits=bits,N=str(N),mode=mode,wall=dur,profile=profile,stats=stats,factor=str(d),cofactor=str(N//d),witness=w[1:])
        if rows:assert stats==rows[0]['stats'],(mode,stats,rows[0]['stats'])
        rows.append(row)
        print(json.dumps(row),flush=True)

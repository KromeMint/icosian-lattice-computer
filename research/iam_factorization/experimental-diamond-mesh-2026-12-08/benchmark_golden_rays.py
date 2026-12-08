#!/usr/bin/env python3
"""Matched fresh balanced synthetic semiprime tests; no factor data passed to solvers."""
import argparse,random,subprocess,time,math,json
from pathlib import Path
from sympy import nextprime
from improve import choose
P=Path(__file__).resolve().parent

def fixture(width):
    rng=random.Random(2026120817+width)
    while True:
        a=int(nextprime((1<<(width//2-1))+rng.getrandbits(width//2-1)));b=int(nextprime((1<<(width//2-1))+rng.getrandbits(width//2-1)));N=a*b
        if a!=b and N.bit_length()==width and a.bit_length()==b.bit_length()==width//2:return N,sorted((a,b))

def config(width):
    if width<=100:return 3000,8192,32,2000,1
    if width<=128:return 10000,16384,48,3000,1
    if width<=160:return 22000,16384,24,20000,2
    if width<=192:return 100000,32768,24,30000,4
    if width<=224:return 300000,32768,24,100000,8
    return 800000,65536,24,600000,8

def run(N,truth,width,mode,limit,cap=None):
    B,M,LP,pp,th=config(width);pp=min(pp,cap) if cap else pp
    exe='golden_ray_mesh' if mode in ('rays','shifted') else ('diamond_mesh_v5' if mode=='old' else 'dual_wedge_mesh_verified')
    m={'old':1,'dedup':1,'dual':2,'hybrid':3,'compiled':4,'rays':5,'shifted':6}[mode]
    argv=[str(P/exe),str(N),str(choose(N)),str(B),str(M),str(LP),str(pp),'1',str(m),str(th)]
    t=time.perf_counter();z=subprocess.run(['timeout',str(limit),*argv],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);wall=time.perf_counter()-t
    row=next((a.split() for a in z.stdout.splitlines() if a.startswith('RESULT ')),None)
    stats={}
    if row:
        stats={row[i]:int(row[i+1]) for i in range(4,len(row),2)};d=int(row[2]);status=row[1];engine=float(row[3]);
        if status=='FACTOR':
            assert 1<d<N and sorted((d,N//d))==truth and N%d==0
            for a in z.stdout.splitlines():
                if a.startswith('WITNESS '):
                    x,y,g,*_=map(int,a.split()[1:]);assert (x*x-y*y)%N==0 and g==d and d in (math.gcd(x-y,N),math.gcd(x+y,N))
    else:status='TIMEOUT' if z.returncode==124 else 'ERROR';d=0;engine=wall
    return dict(width=width,N=str(N),mode=mode,status=status,wall=wall,engine=engine,factor=str(d),config=argv[2:],stats=stats,witness=[a for a in z.stdout.splitlines() if a.startswith('WITNESS ')],progress=z.stderr.splitlines()[-3:])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--widths',type=int,nargs='+',default=[96,128,160]);p.add_argument('--modes',nargs='+',default=['old','dedup','dual','hybrid']);p.add_argument('--limit',type=int,default=180);p.add_argument('--cap',type=int,default=None);a=p.parse_args()
    for w in a.widths:
        N,truth=fixture(w)
        for mode in a.modes:
            r=run(N,truth,w,mode,a.limit,a.cap);print(json.dumps(r),flush=True)

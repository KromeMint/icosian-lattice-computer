"""N-only multiplier/config selection, then a blind large-width factorization."""
from pathlib import Path
from random import Random
from math import log,gcd
from time import perf_counter
from sympy import nextprime,primerange,mobius,isprime
import subprocess,json,sys
P=Path(__file__).resolve().parent
WIDTH=int(sys.argv[1]) if len(sys.argv)>1 else 280
rng=Random(492018+WIDTH)
while True:
    p,q=sorted(int(nextprime(rng.randrange(2**(WIDTH//2-1),2**(WIDTH//2)))) for _ in range(2))
    N=p*q
    if N.bit_length()==WIDTH and p!=q and q<2*p:break
def multiplier(k):
    K=k*N
    n=K%8
    two= 2 if n==1 else 1 if n==5 else .5
    score=two*log(2)-.5*log(k)
    for pp in primerange(3,1000):
        a=K%pp
        if not a:score+=log(pp)/pp
        elif pow(int(a),(pp-1)//2,pp)==1:score+=2*log(pp)/(pp-1)
    return score
ks=sorted((multiplier(k),k) for k in range(1,128) if mobius(k)!=0 and gcd(k,N)==1)[::-1]
k=ks[0][1]
print("BLIND_WIDTH",WIDTH,"N",N,"multiplier",k,"top",ks[:5],flush=True)
cases=[("dual_wedge_phase_transport",1600000,131072,24),("dual_wedge_periodic",1600000,131072,24),("dual_wedge_periodic",1600000,262144,24),("dual_wedge_periodic",2000000,131072,24),("dual_wedge_periodic",2000000,262144,24),("dual_wedge_periodic",1300000,262144,24)]
def parse(text):
    z=next(l.split() for l in text.splitlines() if l.startswith("RESULT "))
    return z[1],int(z[2]),float(z[3]),{z[i]:int(z[i+1]) for i in range(4,len(z),2)}
rows=[]
for engine,B,M,LP in cases:
    args=[str(N),str(k),str(B),str(M),str(LP),'8000','1','4','8']
    st=perf_counter()
    r=subprocess.run([str(P/engine),*args],capture_output=True,text=True)
    wall=perf_counter()-st
    if r.returncode!=0:raise RuntimeError(r.stderr)
    status,d,eng,ss=parse(r.stdout)
    assert status=="UNKNOWN" # tuning is a fixed-size sample, not a main run
    rate=ss['raw']/wall/ss['fb']
    row=dict(executable=engine,B=B,M=M,LP=LP,k=k,wall=wall,engine=eng,raw_per_fb_sec=rate,stats=ss,profile=r.stderr.splitlines()[-1])
    rows.append(row);print("SAMPLE",json.dumps(row),flush=True)
(R:=P/f'periodic_{WIDTH}_tune.json').write_text(json.dumps({'N':str(N),'width':WIDTH,'scores':ks[:5],'rows':rows},indent=2)+'\n')
best=max(rows,key=lambda r:r['raw_per_fb_sec'])
# Raw yield is only a throughput proxy; graph closure behavior may differ.
B,M,LP=best['B'],best['M'],best['LP'];engine=best['executable']
args=[str(k),str(B),str(M),str(LP),'2500000','1','4','8']
print("MAIN",engine,args,flush=True);st=perf_counter()
with (P/f'periodic_{WIDTH}.stderr.log').open('w') as log:
    r=subprocess.run([str(P/engine),str(N),*args],stdout=subprocess.PIPE,stderr=log,text=True)
wall=perf_counter()-st
status,d,eng,ss=parse(r.stdout)
rec=dict(executable=engine,width=WIDTH,N=str(N),config=args,status=status,factor=str(d),wall=wall,engine=eng,stats=ss,output=r.stdout)
if d:
    assert N%d==0 and sorted([d,N//d])==[p,q] and all(isprime(x) for x in (p,q))
    rec['cofactor']=str(N//d)
    for l in r.stdout.splitlines():
        if l.startswith('WITNESS '):
            x,y,z=map(int,l.split()[1:4]);assert (x*x-y*y)%N==0 and z in (gcd(x-y,N),gcd(x+y,N))
print(json.dumps(rec),flush=True)
(P/f'periodic_{WIDTH}.json').write_text(json.dumps(rec,indent=2)+'\n')

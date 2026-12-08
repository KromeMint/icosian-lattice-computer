"""Fresh blind larger-width baseline of the existing compiled dual collector."""
from pathlib import Path
from random import Random
from sympy import nextprime,isprime
import subprocess,time,json,math,sys
P=Path(__file__).resolve().parent
bits=int(sys.argv[1]) if len(sys.argv)>1 else 264
rng=Random(821708+bits)
while True:
    ps=sorted(int(nextprime(rng.randrange(3*2**(bits//2-2),2**(bits//2)))) for _ in range(2))
    N=ps[0]*ps[1]
    if N.bit_length()==bits and ps[0]!=ps[1]:break
args=['1','1000000','65536','24','1000000','1','4','8']
print("BLIND_WIDTH",bits,"N",N,"config",args,flush=True)
st=time.perf_counter()
with (P/f'residual_scale_{bits}.stderr.log').open('w') as log:
    run=subprocess.run([str(P/'dual_wedge_mesh_verified'),str(N),*args],stdout=subprocess.PIPE,stderr=log,text=True)
sec=time.perf_counter()-st
print(run.stdout,flush=True)
record=dict(width=bits,N=str(N),config=args,wall=sec,exit=run.returncode,output=run.stdout)
for l in run.stdout.splitlines():
    if l.startswith('RESULT FACTOR '):
        d=int(l.split()[2]);assert 1<d<N and N%d==0 and sorted([d,N//d])==ps and all(isprime(p) for p in ps)
        record.update(factor=str(d),cofactor=str(N//d),status='FACTOR')
    if l.startswith('WITNESS '):
        x,y,d=map(int,l.split()[1:4]);assert (x*x-y*y)%N==0 and d in [math.gcd(x-y,N),math.gcd(x+y,N)]
if 'status' not in record:record['status']='UNKNOWN'
print(json.dumps(record),flush=True)
(P/f'residual_scale_{bits}.json').write_text(json.dumps(record,indent=2)+'\n')

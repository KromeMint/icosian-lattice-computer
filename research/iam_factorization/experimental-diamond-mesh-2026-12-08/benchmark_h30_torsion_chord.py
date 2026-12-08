"""Fixed, independently sampled fixtures; factors never passed to engine.
Equal B1/B2 and number of actual scalar lanes, random family order fixed.
Seed values are fresh, not selected for smoothness, except bit-size of factors.
"""
from benchmark_h30_projective import fixture
from pathlib import Path
from time import perf_counter
from random import Random
from sympy import nextprime,isprime
import subprocess, json, sys, concurrent.futures
P=Path(__file__).resolve().parent
def run(args):
 bits,small,i,mode,B1,B2,lanes=args
 if small==0:
  rng=Random(6116029+bits*1000+i)
  p=int(nextprime(rng.randrange(1<<(bits-1),(1<<bits)-10000)));assert p.bit_length()==bits
  N=p;post=[p]
 else:
  p,q=fixture(bits,small,i);N=p*q;post=[p,q]
 key=1026120901+bits*1000+i
 start=perf_counter()
 r=subprocess.run([str(P/'h30_torsion_chord'),str(N),str(B1),str(B2),str(lanes),str(key),mode],text=True,capture_output=True,check=True)
 fields=r.stdout.split();status=fields[0];d=int(fields[1]);w=dict(zip(fields[2::2],fields[3::2]))
 assert status in ('FACTOR','UNKNOWN') and all(isprime(t) for t in post)
 if d:assert len(post)==2 and d in post and N%d==0 and 1<d<N
 return dict(bits=bits,small=small,index=i,mode=mode,N=str(N),B1=B1,B2=B2,seed=key,lane_budget=lanes,status=status,factor=str(d),data=w,wall=perf_counter()-start,postcheck=list(map(str,post)))
if __name__=='__main__':
 modes=('chord','suyama')
 group=sys.argv[1] if len(sys.argv)>1 else 'matched'
 if group=='matched':
  jobs=[(b,b//2,i,m,20000,2000000,32) for b in (128,144,160,176) for i in range(20,24) for m in modes]
 elif group=='bridge':
  jobs=[(b,b//2,i,m,100000,10000000,64) for b in (160,176) for i in range(25,27) for m in modes]
 elif group=='deep':
  jobs=[(b,b//2,i,m,100000,10000000,64) for b in (192,208,224,256) for i in range(20,22) for m in modes]
 elif group=='wide':
  jobs=[(b,64,i,m,30000,3000000,32) for b in (256,384,512) for i in range(20,22) for m in modes]
 elif group=='prime':
  jobs=[(b,0,20,m,10000,1000000,8) for b in (128,256,512,1024) for m in modes]
 else:raise ValueError(group)
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv)>2 else 6) as ex:
  for f in concurrent.futures.as_completed([ex.submit(run,j) for j in jobs]):print(json.dumps(f.result()),flush=True)

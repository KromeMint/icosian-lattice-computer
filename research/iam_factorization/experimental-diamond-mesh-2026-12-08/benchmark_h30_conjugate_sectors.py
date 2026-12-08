"""Matched N-only runs: equal scalar-lane budget, same B1/B2, same fixture/RNG."""
from benchmark_h30_projective import fixture
from pathlib import Path
from time import perf_counter
import subprocess, json, sys, concurrent.futures
from sympy import isprime
P=Path(__file__).resolve().parent

def run(args):
 bits,i,mode,B1,B2,lanes=args
 p,q=fixture(bits,bits//2,i); N=p*q
 key=927001+bits*1000+i
 start=perf_counter()
 r=subprocess.run([str(P/'h30_conjugate_sectors'),str(N),str(B1),str(B2),str(lanes),str(key),mode],text=True,capture_output=True,check=True,timeout=180)
 fields=r.stdout.split();status=fields[0];d=int(fields[1]);w=dict(zip(fields[2::2],fields[3::2]))
 assert status in ('FACTOR','UNKNOWN')
 if d:assert d in (p,q) and p*q==N and isprime(p) and isprime(q)
 return dict(bits=bits,index=i,mode=mode,N=str(N),B1=B1,B2=B2,seed=key,lane_budget=lanes,status=status,factor=str(d),data=w,wall=perf_counter()-start,postcheck=[str(p),str(q)])
if __name__=='__main__':
 hard='hard' in sys.argv
 jobs=[(b,i,m,10000,1000000,24) for b in (128,144,160) for i in range(4) for m in ('paired','independent','suyama')] if hard else [(b,i,m,3000,300000,8) for b in (64,80,96,112,128) for i in range(6) for m in ('paired','independent','suyama')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
  for f in concurrent.futures.as_completed([ex.submit(run,j) for j in jobs]):print(json.dumps(f.result()),flush=True)

"""Synthetic independently drawn primes; no smoothness or gap selection except p<q<2p for balanced set."""
from pathlib import Path
from random import Random
from sympy import nextprime,isprime
from time import perf_counter
import subprocess,json,sys,concurrent.futures,math
P=Path(__file__).resolve().parent

def fixture(bits,small,index):
 r=Random(20261208091+bits*10000+small*100+index)
 while True:
  p=int(nextprime(r.randrange(1<<(small-1),1<<small)));q=int(nextprime(r.randrange(1<<(bits-small-1),1<<(bits-small))))
  N=p*q
  if N.bit_length()==bits and p!=q and (small!=bits-small or max(p,q)<2*min(p,q)):return sorted((p,q))

def test(args):
 bits,small,i,B1,B2,nc,mode=args;p,q=fixture(bits,small,i);N=p*q;key=971927+bits*1000+i
 start=perf_counter()
 try:
  r=subprocess.run([str(P/'h30_projective_closure'),str(N),str(B1),str(B2),str(nc),str(key),mode],capture_output=True,text=True,timeout=180,check=True)
  row=r.stdout.split();status=row[0];d=int(row[1]);data=dict(zip(row[2::2],row[3::2]));assert status in ('FACTOR','UNKNOWN')
  if d:assert N%d==0 and d in (p,q) and isprime(p) and isprime(q)
  return dict(bits=bits,small=small,index=i,N=str(N),B1=B1,B2=B2,curves=nc,mode=mode,seed=key,status=status,factor=str(d),wall=perf_counter()-start,data=data,curve_log=r.stderr.splitlines(),postcheck=[str(p),str(q)])
 except subprocess.TimeoutExpired:
  return dict(bits=bits,small=small,index=i,N=str(N),B1=B1,B2=B2,curves=nc,mode=mode,seed=key,status='TIMEOUT',wall=perf_counter()-start,postcheck=[str(p),str(q)])

if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'compare'
 if mode=='compare':jobs=[(b,b//2,i,3000,300000,4,m) for b in (64,80,96,112,128) for i in range(3) for m in ('rational','golden')]
 elif mode=='hard':jobs=[(b,b//2,i,20000,2000000,20,'mixed') for b in (112,128,144) for i in range(2)]
 elif mode=='uneven':jobs=[(b,small,i,20000,2000000,16,'mixed') for b,small in ((160,48),(192,56),(256,64),(320,64)) for i in range(2)]
 else:raise ValueError(mode)
 workers=int(sys.argv[2]) if len(sys.argv)>2 else 4
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
  for f in concurrent.futures.as_completed([ex.submit(test,j) for j in jobs]):print(json.dumps(f.result()),flush=True)

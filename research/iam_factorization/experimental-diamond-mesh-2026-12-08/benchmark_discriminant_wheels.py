"""Matched and fresh direct inverse tests; no planted residues or factor phases."""
from random import Random
from sympy import nextprime,isprime
from math import isqrt
from pathlib import Path
import json,subprocess,time,sys
P=Path(__file__).resolve().parent
def fresh(bits,k):
 rng=Random(681203+bits*7121+k)
 while True:
  p,q=sorted(int(nextprime(rng.randrange(2**(bits//2-1),2**(bits//2)))) for _ in range(2))
  if (p*q).bit_length()==bits and p!=q and q<2*p:return p,q
def choose(N):
 lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
 a,s=1,1
 while s*s<=qhi:a,s=s,a+s
 for _ in range(2):
  if a+s>=1<<29:break
  a,s=s,a+s
 assert s<1<<29
 return s
def run(engine,N,s,bits,kind,expected=None):
 st=time.perf_counter()
 r=subprocess.run([str(P/engine),str(N),str(s)],capture_output=True,text=True)
 z=r.stdout.split();assert r.returncode==0 and z[0]=='FACTOR',(r.stdout,r.stderr)
 d=int(z[1]);assert 1<d<N and N%d==0 and isprime(d) and isprime(N//d)
 if expected:assert d in expected
 row=dict(engine=engine,bits=bits,kind=kind,N=str(N),s=s,factor=str(d),cofactor=str(N//d),wall=time.perf_counter()-st)
 for i in range(2,len(z),2):row[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
 print(json.dumps(row),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='matched':
  engines=sys.argv[2:] or ['fibonacci_discriminant_wheel_batched','fibonacci_discriminant_shift']
  rs=[r for r in map(json.loads,(P/'square_lift_matched.jsonl').read_text().splitlines()) if r['bits']==80]+list(map(json.loads,(P/'square_lift_high.jsonl').read_text().splitlines()))
  for r in rs:
   for e in engines:run(e,int(r['N']),r['s'],r['bits'],'matched')
 elif sys.argv[1]=='fresh':
  engine=sys.argv[2]
  for bits in map(int,sys.argv[3:] or [104,108]):
   p,q=fresh(bits,0);N=p*q
   run(engine,N,choose(N),bits,'fresh',(p,q))

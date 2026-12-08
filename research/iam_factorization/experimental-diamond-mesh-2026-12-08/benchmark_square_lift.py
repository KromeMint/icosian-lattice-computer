from benchmark_overlap_join import case
import subprocess,sys,json,time
from math import isqrt
from pathlib import Path
P=Path(__file__).resolve().parent
engine=sys.argv[1] if len(sys.argv)>1 else 'fibonacci_square_lift'
for bits in list(map(int,sys.argv[2:])) or [32,40,48,56,64,72,80]:
 for k in range(2 if bits<=64 else 1):
  p,q=case(bits,k);N=p*q
  lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);qhi=N//lo
  a,s=1,1
  while s*s<=qhi:a,s=s,a+s
  st=time.perf_counter()
  r=subprocess.run([str(P/engine),str(N),str(s)],capture_output=True,text=True)
  z=r.stdout.split();assert r.returncode==0 and z[0]=='FACTOR' and int(z[1]) in (p,q),(r.stdout,r.stderr)
  row=dict(bits=bits,case=k,N=str(N),s=s,factor=z[1],wall=time.perf_counter()-st)
  for i in range(2,len(z),2):row[z[i]]=float(z[i+1]) if z[i]=='sec' else int(z[i+1])
  print(json.dumps(row),flush=True)

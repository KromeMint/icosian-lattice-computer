"""Matched seed, bound, curve count, and N; only lifted residue period differs."""
from pathlib import Path
import json,subprocess,time,sys,concurrent.futures
from benchmark_h30_projective import fixture,P
from sympy import isprime

# Include a known hit and a capped negative, then fresh 176/192-bit balanced cases.
rows=[json.loads(l) for l in (P/'h30_projective_extreme.jsonl').read_text().splitlines()]
known=[r for r in rows if r['bits']==160 and r['index'] in (0,1)]

def run(r,D):
 N=int(r['N']);p,q=map(int,r['postcheck']);B1=r['B1'];B2=r['B2'];nc=r['curves'];mode=r['mode'];key=r['seed'];start=time.perf_counter()
 base={k:r[k] for k in ('bits','small','index','N','B1','B2','curves','mode','seed','postcheck')};base['D']=D
 try:
  out=subprocess.run([str(P/f'h30_projective_closure_{D}'),str(N),str(B1),str(B2),str(nc),str(key),mode],capture_output=True,text=True,timeout=180,check=True)
  z=out.stdout.split();d=int(z[1]);assert z[0] in ('FACTOR','UNKNOWN') and (not d or (d in (p,q) and N%d==0))
  return dict(base,status=z[0],factor=str(d),wall=time.perf_counter()-start,data=dict(zip(z[2::2],z[3::2])),curve_log=out.stderr.splitlines())
 except subprocess.TimeoutExpired:return dict(base,status='TIMEOUT',wall=time.perf_counter()-start)

if __name__=='__main__':
 if sys.argv[1]=='matched':
  # One 160-bit positive and one hard unresolved fixture, same 8-curve budget
  # for matched timings. Sequential, no simultaneous competing runs here.
  for r in known:
   r=dict(r,curves=8)
   for D in (30,210,2310):print(json.dumps(run(r,D)),flush=True)
 elif sys.argv[1]=='large':
  jobs=[]
  for b in (176,192):
   for i in range(2):
    p,q=fixture(b,b//2,i);jobs.append(dict(bits=b,small=b//2,index=i,N=str(p*q),B1=200000,B2=16000000,curves=64,mode='mixed' if i%2==0 else 'rational',seed=873261+b*1000+i,postcheck=[str(p),str(q)]))
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
   for f in concurrent.futures.as_completed([ex.submit(run,r,2310) for r in jobs]):print(json.dumps(f.result()),flush=True)

"""Synthetic balanced tests; solver receives N and public budget/seed only."""
from pathlib import Path
import json,subprocess,time,sys,concurrent.futures
from benchmark_h30_projective import fixture,P
from sympy import isprime

def run(r,engine):
 N=int(r['N']);p,q=map(int,r['postcheck']);start=time.perf_counter();base=dict(r,engine=engine)
 try:
  out=subprocess.run([str(P/engine),str(N),str(r['B1']),str(r['B2']),str(r['curves']),str(r['seed']),r['mode']],capture_output=True,text=True,timeout=r.get('cap',360),check=True)
  z=out.stdout.split();d=int(z[1]);assert z[0] in ('FACTOR','UNKNOWN') and (not d or d in (p,q) and N%d==0 and isprime(p) and isprime(q))
  return dict(base,status=z[0],factor=str(d),wall=time.perf_counter()-start,data=dict(zip(z[2::2],z[3::2])),curve_log=out.stderr.splitlines())
 except subprocess.TimeoutExpired as e:
  return dict(base,status='TIMEOUT',factor='0',wall=time.perf_counter()-start,curve_log=(e.stderr or b'').decode().splitlines() if isinstance(e.stderr,bytes) else (e.stderr or '').splitlines())

def f(b,i,B1,B2,nc,mode,key=0):
 p,q=fixture(b,b//2,i);return dict(bits=b,small=b//2,index=i,N=str(p*q),B1=B1,B2=B2,curves=nc,mode=mode,seed=806912+b*1000+i+key,postcheck=[str(p),str(q)])

if __name__=='__main__':
 task=sys.argv[1]
 if task=='hard':
  # No curve selection or factor-specific bounds. Different seeds/modes logged.
  jobs=[f(208,0,500000,40000000,96,'rational'),f(208,1,500000,40000000,96,'fib-rational'),f(224,0,500000,40000000,96,'rational'),f(224,1,500000,40000000,96,'fib-mixed'),f(240,0,500000,40000000,96,'fib-rational'),f(256,0,500000,40000000,96,'rational')]
  with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
   for z in concurrent.futures.as_completed([ex.submit(run,r,'h30_golden_euclidean') for r in jobs]):print(json.dumps(z.result()),flush=True)
 elif task=='matched':
  rows=[json.loads(l) for l in (P/'h30_lift_matched.jsonl').read_text().splitlines() if json.loads(l)['D']==2310]
  for r in rows:
   for engine in ('h30_projective_closure_2310','h30_golden_binary','h30_golden_euclidean'):
    base={k:r[k] for k in ('bits','small','index','N','B1','B2','curves','mode','seed','postcheck')};print(json.dumps(run(base,engine)),flush=True)
 elif task=='family':
  jobs=[f(b,i,10000,1000000,8,m) for b in (96,112,128) for i in range(6) for m in ('rational','fib-rational','golden','fib-golden')]
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
   for z in concurrent.futures.as_completed([ex.submit(run,r,'h30_golden_euclidean') for r in jobs]):print(json.dumps(z.result()),flush=True)

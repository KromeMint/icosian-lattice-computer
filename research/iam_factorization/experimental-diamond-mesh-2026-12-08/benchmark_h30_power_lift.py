"""Matched linear/quadratic lifts: same seeds, prime-mask bounds and curve cap."""
from benchmark_h30_euclidean import f,run
import concurrent.futures,json,sys
if __name__=='__main__':
 jobs=[]
 for b in (80,96,112,128):
  for i in range(8):
   r=f(b,i+20,3000,300000,4,'fib-mixed' if i%2 else 'rational');jobs.extend((r,'h30_lift_2310_'+str(k)) for k in (1,2))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
  for z in concurrent.futures.as_completed([ex.submit(run,r,e) for r,e in jobs]):print(json.dumps(z.result()),flush=True)

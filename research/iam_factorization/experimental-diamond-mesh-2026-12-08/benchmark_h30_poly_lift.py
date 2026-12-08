"""Matched polynomial extension: all fixtures logged; no residual-order selection."""
from benchmark_h30_euclidean import f,run
import concurrent.futures,json
if __name__=='__main__':
 jobs=[]
 for b in (48,64,80):
  for i in range(48):
   r=f(b,i+100,300,10000,2,'rational');jobs.extend((r,'h30_poly_'+m) for m in ('linear','square','shifted'))
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  for z in concurrent.futures.as_completed([ex.submit(run,r,e) for r,e in jobs]):print(json.dumps(z.result()),flush=True)

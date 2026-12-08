"""Fresh balanced 200/208-bit cases, exact quadratic h30 lift, no order selection."""
from benchmark_h30_euclidean import f,run
import concurrent.futures,json
if __name__=='__main__':
 jobs=[]
 for b in (200,208):
  for i in (2,3):
   r=f(b,i,250000,20000000,128,'rational' if i==2 else 'fib-rational',key=19000001);r['cap']=240;jobs.append(r)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  for z in concurrent.futures.as_completed([ex.submit(run,r,'h30_lift_30030_2') for r in jobs]):print(json.dumps(z.result()),flush=True)

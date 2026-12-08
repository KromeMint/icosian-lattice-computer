from benchmark_mesh import *
from concurrent.futures import ThreadPoolExecutor
import sympy
def choose(N):
 ps=list(sympy.primerange(3,500))
 def score(k):
  m=k*N
  return -.5*math.log(k)+math.log(2)*(2 if m%8==1 else 1 if m%8==5 else .5)+sum(math.log(p)*(2/(p-1) if pow(m%p,(p-1)//2,p)==1 else 1/p if m%p==0 else 0) for p in ps)
 return max((1,2,3,5,6,10,15,30),key=score)
if __name__=='__main__':
 which=sys.argv[1]
 if which=='ladder':
  sel=[r for r in rows if 143<=r['bits']<=192]; conf=lambda r:(22000,16384,24,16000) if r['bits']<=160 else (100000,32768,24,30000)
 elif which=='wide':
  sel=[r for r in rows if r['bits']>=224];conf=lambda r:(300000,32768,24,50000) if r['bits']==224 else (700000,65536,24,70000)
 with (P/('improved_'+which+'.jsonl')).open('w') as f:
  with ThreadPoolExecutor(max_workers=2) as pool:
   for r in pool.map(lambda r:run(r,choose(r['N']),120,conf(r),method=1),sel):f.write(json.dumps(r)+'\n');f.flush()

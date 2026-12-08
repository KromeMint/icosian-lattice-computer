from benchmark_mesh import *
from concurrent.futures import ThreadPoolExecutor
which=sys.argv[1]
if which=='192':
 r=rows[1]; tests=[(r,1,(80000,65536,24,18000)),(r,1,(160000,131072,24,12000)),(r,1,(40000,32768,24,30000)),(r,5,(160000,131072,24,18000))]
elif which=='224':
 r=next(x for x in rows if x['bits']==224); tests=[(r,1,(250000,131072,16,30000)),(r,1,(500000,262144,16,20000)),(r,5,(500000,262144,24,20000))]
elif which=='256':
 r=next(x for x in rows if x['bits']==256); tests=[(r,1,(1000000,262144,24,25000)),(r,5,(1000000,262144,24,25000))]
with (P/('tune'+which+'.jsonl')).open('w') as f:
 with ThreadPoolExecutor(max_workers=2) as pool:
    jobs=[pool.submit(run,r,k,110,c) for r,k,c in tests]
    for j in jobs:f.write(json.dumps(j.result())+'\n');f.flush()

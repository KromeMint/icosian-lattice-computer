"""Extend the span cap uniformly for the four unresolved large trials."""
from compressed_phase import search
from benchmark_compression import PRIMES
from pathlib import Path
import json
def run():
    root=Path(__file__).parent;out=[]
    for row in json.loads((root/'compression_benchmark.json').read_text()):
        if row['k']<=32 or row['mode']!='segmented16' or row['status']=='FOUND':continue
        N,k=row['N'],row['k']
        result=search(N,k,64,PRIMES,first=True,max_span=1<<35)
        if result['status']=='FOUND':assert result['factors']==[(row['p'],row['q'])]
        out.append(dict(k=k,N=N,p=row['p'],q=row['q'],span_cap=1<<35,**{a:b for a,b in result.items() if a!='trace'}))
        (root/'recovery_large.json').write_text(json.dumps(out,indent=2)+'\n')
        print(k,N,result['status'],result['checks'],result['scanned'],result['elapsed_s'],flush=True)
if __name__=='__main__':run()

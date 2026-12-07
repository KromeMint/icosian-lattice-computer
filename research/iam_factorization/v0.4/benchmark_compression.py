from compressed_phase import search,phase_classes,count_phases
from signed_square import search as old_search
from benchmark_wheel import pair
from random import Random
from pathlib import Path
from time import perf_counter
import json,csv
PRIMES=(7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67)
ROOT=Path(__file__).parent
def run():
    jobs=[(r['k'],r['trial'],r['p'],r['q']) for r in json.loads((ROOT/'square_benchmark.json').read_text()) if r['modulus']==1920]
    # Additional random trials, seeded independent of the existing corpus.
    rng=Random(20261207+300)
    for k in (36,40):
        for t in range(3):
            p,q=pair(k,rng);jobs.append((k,t,p,q))
    rows=[]
    for k,t,p,q in jobs:
        N=p*q
        modes=['old1920','matched-e7','compressed-e64','segmented9','segmented16'] if k<=32 else ['old1920','segmented16']
        for first in (True,False) if k<=32 else (True,):
            matched=None
            for mode in modes:
                if mode=='old1920':r=old_search(N,k,m=1920,limit=500000,projected=True,first=first)
                else:r=search(N,k,e=7 if mode=='matched-e7' else 64,
                              primes=PRIMES[:9] if mode=='segmented9' else PRIMES if mode=='segmented16' else (),
                              limit=500000,max_span=1<<30,first=first)
                assert all(a*b==N for a,b in r['factors'])
                if r['status'] in ('EXACT','FOUND'):assert r['factors']==[(p,q)],(N,mode,r)
                if mode=='old1920':matched=r
                if mode=='matched-e7':
                    assert r['checks']==matched['checks'] and r['factors']==matched['factors']
                    assert r['status'].split('_')[0]==matched['status'].split('_')[0]
                row=dict(k=k,trial=t,N=N,p=p,q=q,first=first,mode=mode,**{a:b for a,b in r.items() if a!='trace'})
                rows.append(row)
                print(f'{k:2} {t} {int(first)} {mode:16} {r["status"]:22} checks={r["checks"]:7} scan={r.get("scanned",0):12} s={r["elapsed_s"]:.5f}',flush=True)
            (ROOT/'compression_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
            with (ROOT/'compression_benchmark.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=sorted(set().union(*(r.keys() for r in rows))));w.writeheader();w.writerows(rows)
    scales=[]
    for N in (9310009137096905801,14042989124939798627):
        for e in (3,7,20,32,64,128,256):
            start=perf_counter();lanes,nodes=phase_classes(N,e)
            M=15*2**e;scales.append(dict(N=N,e=e,modulus=M,phases=count_phases(lanes,M),classes=len(lanes),nodes=nodes,seconds=perf_counter()-start))
    (ROOT/'scale_benchmark.json').write_text(json.dumps(scales,indent=2)+'\n')
if __name__=='__main__':run()

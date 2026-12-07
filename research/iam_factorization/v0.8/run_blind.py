from pathlib import Path
from progressive import search
from benchmark_fresh import P24
from brent_control import brent
import json,sys
def main():
    mode=sys.argv[1]
    rows=[]
    for r in json.loads(Path('blind_inputs.json').read_text()):
        N,k=r['N'],r['k']
        if mode=='atlas':
            Q={40:15,48:31,52:63}[k]
            a=search(N,k,Q=Q,primes=P24,fold=4,base_index=1<<10,max_total_span=1<<44,index_cap=1<<35,identity=False)
        elif mode in ('paired','promise'):
            from progressive_projection import search as paired_search
            Q={40:15,48:31,52:63}[k]
            a=paired_search(N,k,Q=Q,primes=P24,fold=4,base_index=1<<10,max_total_span=1<<44,index_cap=1<<35,identity=False,promise=mode=='promise')
        elif mode=='brent':a=brent(N,40_000_000)
        else:raise ValueError(mode)
        rows.append(dict(**r,mode=mode,**a))
        Path(mode+'_results.json').write_text(json.dumps(rows,indent=2)+'\n')
        print(k,r['trial'],mode,a['status'],a.get('checks',a.get('steps')),a.get('indexed_span'),a['elapsed_s'],flush=True)
if __name__=='__main__':main()

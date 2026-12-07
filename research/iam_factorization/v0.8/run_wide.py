from pathlib import Path
from types import ModuleType
from benchmark_fresh import P24
import sys,json
from time import perf_counter
from brent_control import brent
from smooth_controls import stage1
ROOT=Path(__file__).resolve().parent
def run(mode):
    r=json.loads((ROOT/'blind_input.json').read_text());N,k=r['N'],r['k']
    if mode=='paired':
        s=(ROOT/'progressive_projection.py').read_text()
        s=s.replace('from weighted_scan import scan','from weighted_scan_cached import scan')
        tag="        stats['waves']+=1\n"
        assert s.count(tag)==1
        s=s.replace(tag,tag+"        print('WAVE',stats['waves'],'windows',stats['windows'],'indexed',stats['indexed_span'],'checks',stats['checks'],'elapsed',round(perf_counter()-start,3),flush=True)\n")
        mod=ModuleType('wide_solver');sys.modules[mod.__name__]=mod;exec(compile(s,'progressive_projection.py','exec'),mod.__dict__)
        z=mod.search(N,k,Q=127,e=64,primes=P24+(107,109,113,127),fold=7,fold_min=16384,base_index=1024,
                   max_total_span=1<<48,index_cap=1<<38,max_windows=300000,limit=2000000,identity=False,promise=False,trace=True)
    elif mode=='brent':z=brent(N,160_000_000)
    elif mode in ('p-1','p+1'):z=stage1(N,100000,mode)
    else:raise ValueError(mode)
    (ROOT/f'{mode}_result.json').write_text(json.dumps(dict(**r,mode=mode,**z),indent=2)+'\n')
    print('RESULT',json.dumps({k:v for k,v in z.items() if k not in ('records','trace')}),flush=True)
if __name__=='__main__':run(sys.argv[1])

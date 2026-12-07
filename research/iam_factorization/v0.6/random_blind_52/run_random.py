"""Run original v0.6 paired search with progress-only instrumentation.
The worker reads the public input file, never witnesses.json."""
from pathlib import Path
import importlib.util,sys,json,time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from benchmark_fresh import P24
from brent_control import brent
from smooth_controls import stage1
from hashlib import sha256
def load_search():
    source=(ROOT.parent/'progressive_projection.py').read_text()
    tag="        stats['waves']+=1\n"
    assert source.count(tag)==1
    s=source.replace(tag,tag+"        print('WAVE',stats['waves'],'windows',stats['windows'],'indexed',stats['indexed_span'],'checks',stats['checks'],'elapsed',round(perf_counter()-start,3),flush=True)\n")
    # Register module for dataclass decoration. One logging statement is the only edit.
    from types import ModuleType
    mod=ModuleType('progress_with_logging');sys.modules[mod.__name__]=mod;exec(compile(s,'progressive_projection.py','exec'),mod.__dict__)
    return mod.search
def run(i,mode):
    r=json.loads((ROOT/'blind_inputs.json').read_text())[i];N,k=r['N'],r['k']
    print('START',i,mode,N,k,flush=True)
    if mode=='paired':
        a=load_search()(N,k,Q=63,e=64,primes=P24,fold=4,fold_min=100000,base_index=1024,
            max_total_span=1<<44,index_cap=1<<36,max_windows=100000,limit=500000,identity=False,promise=False,trace=True)
    elif mode=='brent':a=brent(N,80_000_000)
    elif mode in ('p-1','p+1'):a=stage1(N,100000,mode)
    else:raise ValueError(mode)
    a=dict(**r,mode=mode,**a)
    p=ROOT/f'{mode}_{i}.json';p.write_text(json.dumps(a,indent=2)+'\n')
    print('RESULT',json.dumps({k:v for k,v in a.items() if k not in ('records','trace')}),flush=True)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2])

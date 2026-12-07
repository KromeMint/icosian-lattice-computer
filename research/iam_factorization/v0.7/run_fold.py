import sys,json
from pathlib import Path
from benchmark_fresh import P24
from types import ModuleType
from hashlib import sha256
def run(i):
    r=json.loads(Path('inputs.json').read_text())[i];N,k=r['N'],r['k']
    # Same search, only fold thresholds changed; wave logging.
    s=Path('progressive_projection.py').read_text()
    tag="        stats['waves']+=1\n"
    s=s.replace(tag,tag+"        print('WAVE',stats['waves'],'windows',stats['windows'],'indexed',stats['indexed_span'],'checks',stats['checks'],'elapsed',round(perf_counter()-start,3),flush=True)\n")
    mod=ModuleType('logging_solver');sys.modules[mod.__name__]=mod;exec(compile(s,'progressive_projection.py','exec'),mod.__dict__)
    z=mod.search(N,k,Q=63,e=64,primes=P24,fold=6,fold_min=16384,base_index=1024,max_total_span=1<<44,index_cap=1<<35,max_windows=100000,identity=False,promise=False,trace=True)
    Path(f'fold_{i}.json').write_text(json.dumps(dict(**r,mode='deeper_fold',**z),indent=2)+'\n')
    print('RESULT',json.dumps({k:v for k,v in z.items() if k not in ('records','trace')}),flush=True)
if __name__=='__main__':run(int(sys.argv[1]))

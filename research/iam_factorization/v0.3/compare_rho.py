"""Independent first-factor control. Timings are single-run Python values."""
from pathlib import Path
from compressed_phase import search
from first_factor_comparison import rho
from benchmark_compression import PRIMES
import json
def run():
    root=Path(__file__).parent;out=[]
    for r in json.loads((root/'compression_benchmark.json').read_text()):
        if r['mode']!='segmented16' or not r['first'] or r['k']<20:continue
        N,k=r['N'],r['k'];expected=[[r['p'],r['q']]]
        for mode in ('segmented16','rho'):
            a=search(N,k,64,PRIMES,first=True) if mode=='segmented16' else rho(N)
            if a['status']=='FOUND':assert [list(z) for z in a['factors']]==expected
            row=dict(mode=mode,k=k,N=N,**{b:c for b,c in a.items() if b!='trace'})
            out.append(row)
            print(f'{k} N={N} {mode} {a["status"]} checks_or_steps={a.get("checks",a.get("steps"))} s={a["elapsed_s"]:.6f}',flush=True)
        (root/'rho_comparison.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()

"""First verified nontrivial factor, compared to independent classical rho.
Do not conflate this with complete factor-set enumeration."""
from math import gcd
from time import perf_counter
from random import Random
from signed_square import search
from pathlib import Path
import json
def rho(N,limit=10_000_000):
    rng=Random(123+N);steps=0;start=perf_counter()
    while steps<limit:
        x=y=rng.randrange(2,N-1);c=rng.randrange(1,N-1);d=1
        while d==1 and steps<limit:
            x=(x*x+c)%N;y=(y*y+c)%N;y=(y*y+c)%N;steps+=3
            d=gcd(abs(x-y),N)
        if 1<d<N:
            return dict(status='FOUND',factors=[sorted((d,N//d))],steps=steps,elapsed_s=perf_counter()-start)
    return dict(status='UNKNOWN_BUDGET',factors=[],steps=steps,elapsed_s=perf_counter()-start)
def run():
    root=Path(__file__).parent;out=[]
    for r in json.loads((root/'square_benchmark.json').read_text()):
        if r['modulus']!=1920 or r['k']<20:continue
        N=r['N'];k=r['k']
        for mode in ('square-1920','projected-1920','rho'):
            if mode=='rho':a=rho(N)
            else:a=search(N,k,1920,10_000_000,projected=mode=='projected-1920',first=True)
            assert a['status']=='FOUND' and [tuple(z) for z in a['factors']]==[(r['p'],r['q'])]
            out.append(dict(mode=mode,k=k,N=N,**{b:c for b,c in a.items() if b!='trace'}))
            print(f'{k} N={N} {mode} checks={a.get("checks",a.get("steps"))} seconds={a["elapsed_s"]:.6f}',flush=True)
    (root/'first_factor_comparison.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()

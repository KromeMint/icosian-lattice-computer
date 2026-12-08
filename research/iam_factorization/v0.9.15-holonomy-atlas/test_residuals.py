"""Frozen six-residual test: only new native phases; matched W,L."""
import json
from pathlib import Path
from collections import Counter
from fractions import Fraction
import sewn_solver
from holonomy_atlas import catalogue
from sewn_geometry import catalogue as old
from time import perf_counter
def encode(v):
    if isinstance(v,Fraction):return str(v)
    raise TypeError(type(v))
def new_catalogue():
    B=old();C=catalogue()
    seen={abs(w['t']) for w in B['words']}
    seenp={tuple(sorted(map(abs,p['t']))) for p in B['pairs']}
    return dict(words=tuple(w for w in C['words'] if abs(w['t']) not in seen),
                pairs=tuple(p for p in C['pairs'] if tuple(sorted(map(abs,p['t']))) not in seenp))
def solve(n,W,L):
    original=sewn_solver.catalogue
    try:
        sewn_solver.catalogue=new_catalogue
        return sewn_solver.solve(n,lift_width=W,max_width=L)
    finally:sewn_solver.catalogue=original
if __name__=='__main__':
    A=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text())
    C=new_catalogue();start=perf_counter()
    Path('new_catalogue.json').write_text(json.dumps(C,default=encode,separators=(',',':')))
    print('catalogue',len(C['words']),len(C['pairs']),flush=True)
    out=[]
    for x in A:
        n=x['residual'];r=solve(n,4096,1024)
        if r['status']=='FACTOR':assert 1<r['factor']<n and n%r['factor']==0
        print(str(x['parent'])[:10],n.bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter((s['kind'],s['status']) for s in r['ledger'])),flush=True)
        out.append(dict(parent=x['parent'],neighbor=x['neighbor'],residual=n,result=r))
        Path('matched_residuals.json').write_text(json.dumps(out,default=encode,separators=(',',':')))
    print('total',perf_counter()-start,flush=True)

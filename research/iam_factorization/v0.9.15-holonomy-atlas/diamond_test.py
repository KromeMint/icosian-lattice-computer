"""Complete matched schedule on every new commuting diamond relationship."""
from diamond_atlas import new_catalogue
from pathlib import Path
from fractions import Fraction
import json,multiprocessing as mp
from collections import Counter
from time import perf_counter
import sewn_solver
C=None
def worker(x):
    orig=sewn_solver.catalogue
    try:
        sewn_solver.catalogue=lambda:C
        r=sewn_solver.solve(x['residual'],lift_width=4096,max_width=1024)
    finally:sewn_solver.catalogue=orig
    if r['status']=='FACTOR':assert 1<r['factor']<x['residual'] and x['residual']%r['factor']==0
    return dict(parent=x['parent'],neighbor=x['neighbor'],residual=x['residual'],result=r)
if __name__=='__main__':
    t=perf_counter();C=new_catalogue();print('native diamond',len(C['words']),len(C['pairs']),'catalogue seconds',perf_counter()-t,flush=True)
    Path('diamond_catalogue.json').write_text(json.dumps(C,default=str,separators=(',',':')))
    rows=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text());out=[];a=perf_counter()
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,rows):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter((s['kind'],s['status']) for s in r['ledger'])),flush=True)
            Path('diamond_residuals.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-a,flush=True)

"""Wider observed atlas, same smooth envelope and fold axis."""
from golden_rank_lift import atlas,solve
from pathlib import Path
import json,multiprocessing as mp
from time import perf_counter
def worker(x):
    r=solve(x['residual'],4096,1024,16384)
    if r['status']=='FACTOR':assert 1<r['factor']<x['residual'] and x['residual']%r['factor']==0
    return dict(parent=x['parent'],neighbor=x['neighbor'],residual=x['residual'],result=r)
if __name__=='__main__':
    t=perf_counter();A=atlas(4096,16384)
    print('atlas primes',A['primes'],'rank checks',sum(r['rank_checks'] for r in A['rows']),'base bits',A['base_bits'],'max extra bits',max(r['extra'].bit_length() for r in A['rows']),'max multiplier',max(rec['multiplier'] for r in A['rows'] for rec in r['records']),'seconds',perf_counter()-t,flush=True)
    Path('wide_rank_atlas.json').write_text(json.dumps(A,separators=(',',':')))
    rows=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text());out=[];a=perf_counter()
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,rows):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),flush=True)
            Path('wide_rank_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-a,flush=True)

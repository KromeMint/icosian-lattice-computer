"""Matched shared lift on newly added mixed orthogonal chord channels.
Five original residuals and the 200-bit cofactor of the recovered sixth.
No width, exponent, or search kernel changes from v0.9.15.
"""
from pathlib import Path
import json,multiprocessing as mp,sys
from fractions import Fraction
from time import perf_counter
from collections import Counter
import shared_lift as S
from math import gcd

def prepare(prefix="triangle"):
    C=json.loads(Path(prefix+'_catalogue.json').read_text())
    for w in C['words']:w['t']=Fraction(w['t'])
    for p in C['pairs']:p['t']=tuple(map(Fraction,p['t']))
    for w in C['golden']:w['t']=tuple(map(Fraction,w['t']));w['s']=tuple(w['s']);w['D']=tuple(w['D'])
    S.C=C
    S.E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)

def worker(x):
    r=S.solve(x['residual'],1024)
    if r['status']=='FACTOR':assert 1<r['factor']<x['residual'] and x['residual']%r['factor']==0
    return x|dict(result=r)

if __name__=='__main__':
    prefix=sys.argv[1] if len(sys.argv)>1 else "triangle"
    prepare(prefix)
    rows=json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_results.json').read_text())
    inputs=[]
    for x in rows:
        r=x['result'];n=x['residual']
        inputs.append(dict(parent=x['parent'],neighbor=x['neighbor'],residual=n//r['factor'] if r['status']=='FACTOR' else n,
                           previous_residual=n,previous_factor=r.get('factor')))
    print('shared E bits',S.E.bit_length(),'L',1024,'new channels', {k:len(S.C[k]) for k in ('words','pairs','golden')},flush=True)
    t=perf_counter();out=[]
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,inputs):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter((s['kind'],s.get('status')) for s in r['ledger'])),flush=True)
            Path(prefix+'_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-t,flush=True)

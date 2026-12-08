"""Use certified polynomial residuals to count recovered fields; no hidden
count or group order is supplied to either interval solver."""
from pathlib import Path
from math import prod
import json,sys
from verify_h30_polynomial_lifts import verify_power
from verify_h30_projective_closure import Mont,fields
from iam_large_prime_field_stress_2026_12_08 import GeneralCurve
import iam_h30_recovered_field_count_2026_12_08 as table
import iam_h30_fixed_route_count_2026_12_08 as fixed
from time import perf_counter

cache={}
def setup(r):
 key=r['N']
 if key in cache:return cache[key]
 d=int(r['factor']);w=r['data'];h=next(h for h in verify_power(r)['arms'] if h.get('residual_factors') and h['root'] is not None)
 ell=max(map(int,h['residual_factors']));f=next(f for f in fields(d,int(w['golden'])) if f.root==h['root']);E=Mont(f,int(w['sigma_a']),int(w['sigma_b']))
 A=f.m(E.A,E.B);B=f.m(E.B,E.B);z=f.div(A,3);a=f.s(B,f.m(A,z));b=f.s(f.k(f.pow(z,3),2),f.m(B,z));C=GeneralCurve(f,a,b);P=(f.a(f.m(E.B,E.P[0]),z),B);assert C.on(P)
 cache[key]=(d,ell,C,P,h['root']);return cache[key]

if __name__=='__main__':
 table.setup=setup;fixed.setup=setup
 for name in sys.argv[1:]:
  for l in Path(name).read_text().splitlines():
   r=json.loads(l)
   if r['status']!='FACTOR' or r['bits']<200 or r['data']['stage']!='stage2':continue
   t=perf_counter();setup(r);setup_time=perf_counter()-t
   A=table.count(r);B=fixed.count(r);assert A['count']==B['count'] and A['seed_certificate']['order']==B['seed_order'];print(json.dumps(dict(setup_replay_seconds=setup_time,table=A,fixed=B)),flush=True)

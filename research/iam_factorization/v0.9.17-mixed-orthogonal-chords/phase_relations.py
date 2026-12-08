"""Exact source-pair relations in Q(phi), independent of test moduli.
T_m(t)=+-T_n(u) implies equality at every common even lift E.
These are global relations; not proper-factor witnesses.
"""
from fractions import Fraction as F
from pathlib import Path
from math import gcd
from collections import Counter
from carrier import mul,sub,neg
import json
def trace_seq(t,K=12):
    a,b=(F(2),F(0)),t;v=[]
    for k in range(1,K+1):
        v.append(b);a,b=b,sub(mul(t,b),a)
    return v
def rel(t,u):
    a,b=trace_seq(t),trace_seq(u)
    matches=[(i,j,1 if x==y else -1) for i,x in enumerate(a,1) for j,y in enumerate(b,1) if x==y or x==neg(y)]
    return min(matches,key=lambda x:(max(x[:2]),sum(x[:2]),x)) if matches else None
def cls(t,x):return tuple(map(F,t)) if x else (F(t),F(0))
E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
out=[]
for pre in ('triangle','double','raw_pair'):
    C=json.loads(Path(pre+'_catalogue.json').read_text())
    for kind,name in [('rational_pair','pairs'),('direct_pair','direct_pairs')]:
        for i,p in enumerate(C.get(name,[])):
            t,u=(cls(t,kind=='direct_pair') for t in p['t'])
            r=rel(t,u)
            if r:
                m,n,s=r;g=gcd(m,n);assert E%g==0 and (s==1 or E//g%2==0)
                a,b=m//g,n//g
                out.append(dict(atlas=pre,kind=kind,id=i,traces=p['t'],m=m,n=n,sign=s,lifted_m=a,lifted_n=b,expected_identical_lift=(a==b==1),expected_aliases_at_L1024=None if a==b==1 else 1024//max(a,b),source=p['source']))
print('exact power relations (m,n <= 12)',len(out),Counter((x['atlas'],x['kind']) for x in out))
for x in out: print(x['atlas'],x['kind'],x['id'],x['traces'],(x['m'],x['n'],x['sign']),x['expected_aliases_at_L1024'])
Path('phase_relations.json').write_text(json.dumps(out,indent=2))

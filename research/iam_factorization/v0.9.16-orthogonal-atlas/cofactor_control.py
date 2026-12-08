"""Complete the prior shared atlas on the reduced 200-bit residual.
This is the unchanged control, not recovery credit for orthogonals.
"""
from pathlib import Path
from fractions import Fraction as F
from sewn_geometry import catalogue
import shared_lift as S
import json
P=Path('../v0.9.15-holonomy-atlas')
def read(n):return json.loads((P/n).read_text())
def prepare():
    w={};p={}
    for C in (catalogue(),read('new_catalogue.json'),read('diamond_catalogue.json')):
        for r in C['words']:
            t=F(r['t']);w.setdefault(abs(t),r|{'t':t})
        for r in C['pairs']:
            t=tuple(map(F,r['t']));p.setdefault(tuple(sorted(map(abs,t))),r|{'t':t})
    g=read('golden_catalogue.json')['words']
    for r in g:r['t']=tuple(map(F,r['t']));r['s']=tuple(r['s']);r['D']=tuple(r['D'])
    S.C=dict(words=list(w.values()),pairs=list(p.values()),golden=g)
    assert [len(S.C[k]) for k in ('words','pairs','golden')]==[90,251,29]
    S.E=int(read('shared_lift_exponent.json')['E_hex'],16)
if __name__=='__main__':
    prepare()
    x=read('recovered_factor_proof.json');n=x['cofactor']
    print('unchanged control',n.bit_length(),'bits',S.E.bit_length(),'exponent bits',flush=True)
    r=S.solve(n,1024)
    if r['status']=='FACTOR':assert 1<r['factor']<n and n%r['factor']==0
    Path('cofactor_control.json').write_text(json.dumps(dict(parent=x['parent'],neighbor=x['neighbor'],residual=n,result=r),separators=(',',':')))
    print(r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),flush=True)

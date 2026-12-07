"""Separate post-search verifier. It is not imported by the solver."""
from pathlib import Path
from hashlib import sha256
from random import Random
from math import prod
import json,csv
from generate_random_rough import draw,verify_prime,K,B
ROOT=Path(__file__).resolve().parent
def main():
    raw=(ROOT/'witnesses.json').read_bytes()
    assert sha256(raw).hexdigest()==(ROOT/'witness_commitment.txt').read_text().split()[0]
    w=json.loads(raw);rng=Random(int(w['seed']))
    assert w['K']==K and w['B']==B
    for i,x in enumerate(w['draws']):
        ref=draw(rng);assert ref=={k:v for k,v in x.items() if k!='certificates'}
        assert x['accepted']==(i==len(w['draws'])-1)
    x=w['draws'][-1];p,q,N=x['p'],x['q'],x['N']
    r=json.loads((ROOT/'blind_input.json').read_text())
    assert p*q==N==r['N'] and p.bit_length()==q.bit_length()==K
    for z,c in x['certificates'].items():assert verify_prime(int(z),c)
    for n in (p,q,*x['largest'].values()):assert str(n) in x['certificates']
    for key,n in [('p-1',p-1),('p+1',p+1),('q-1',q-1),('q+1',q+1),('q-p',q-p)]:
        f=x['decompositions'][key];assert prod(int(a)**b for a,b in f.items())==n
        assert max(map(int,f))==x['largest'][key]>B
    rows=[]
    for mode in ('paired','brent','p-1','p+1'):
        z=json.loads((ROOT/f'{mode}_result.json').read_text());assert z['N']==N
        if z['status']=='FOUND':
            assert z['factors']==([[p,q]] if mode in ('paired','brent') else [p,q])
        else:assert z['status'].startswith('UNKNOWN') or z['status']=='NO_FACTOR_STAGE1'
        row=dict(mode=mode,status=z['status'],N=N,p=p if z['status']=='FOUND' else '',q=q if z['status']=='FOUND' else '',checks=z.get('checks',''),
                 indexed_span=z.get('indexed_span',''),windows=z.get('windows',''),waves=z.get('waves',''),steps=z.get('steps',''),elapsed_s=z['elapsed_s'])
        if mode=='paired':
            assert z['promise']==False and z['indexed_span']<=1<<38
            assert sum(a['indexed_span'] for a in z['records'])==z['indexed_span']
            assert sum(a['checks'] for a in z['records'])==z['checks']
            if z['status']=='FOUND':
                f=z['records'][-1];m,n,s=[f[k] for k in ('m','n','scale')]
                a=(m*p+n*q)//s;b=(m*p-n*q)//s;assert a*a-b*b==f['radicand']
                assert f['lo']<=a<=f['hi'] and s*(a+b)==2*m*p and s*(a-b)==2*n*q
                row.update(m=m,n=n,scale=s,x=a,y=b,clock=a%120//30,phase=a%30)
        rows.append(row);print(row)
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (ROOT/'results.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=keys);writer.writeheader();writer.writerows(rows)
    print('PASS seed replay, witness commitment, prime certs, all five non-smoothness criteria, recovered factors and recorded budgets')
    print('WITNESS',p,q,'largest',x['largest'])
if __name__=='__main__':main()

"""Reveal precommitted witnesses only after every blind/control run ends."""
from pathlib import Path
from hashlib import sha256
from random import Random
from math import prod
from sympy import factorint
from generate import sample,verify_prime,certify
import json,csv
P=Path(__file__).resolve().parent
def main():
    wb=(P/'witnesses.json').read_bytes()
    assert sha256(wb).hexdigest()==(P/'witness_commitment.txt').read_text().split()[0]
    w=json.loads(wb);rng=Random(int(w['seed']))
    pub=json.loads((P/'blind_inputs.json').read_text());rows=[];audits=[]
    for r,v in zip(w['rows'],pub):
        k,p,q,N,i=[r[key] for key in ('k','p','q','N','trial')]
        a,c=sample(rng,k);b,d=sample(rng,k)
        while a==b:b,e=sample(rng,k);d+=e
        assert sorted((a,b))==[p,q] and [c,d]==r['attempts']
        assert p*q==N==v['N'] and p.bit_length()==q.bit_length()==k and i==v['trial']
        assert all(verify_prime(x,r['certificate'][str(x)]) for x in (p,q))
        af={}
        for label,n in [('p-1',p-1),('p+1',p+1),('q-1',q-1),('q+1',q+1),('q-p',q-p)]:
            f={int(a):int(e) for a,e in factorint(n).items()}
            assert prod(a**e for a,e in f.items())==n
            l=max(f);cert=certify(l);assert verify_prime(l,cert)
            af[label]=dict(value=n,factors=f,largest_prime=l,largest_prime_bits=l.bit_length(),B100000_smooth=l<=100000,largest_prime_certificate=cert)
        audits.append(dict(trial=i,k=k,N=N,product_bits=N.bit_length(),p=p,q=q,neighbours=af))
        for mode in ('paired','brent','p-1','p+1'):
            z=json.loads((P/f'{mode}_{i}.json').read_text());assert z['N']==N and z['trial']==i
            status=z['status']
            if status=='FOUND':
                f=z['factors']
                if mode in ('paired','brent'):assert f==[[p,q]]
                else:assert f==[p,q]
            else:assert status.startswith('UNKNOWN') or status=='NO_FACTOR_STAGE1'
            rows.append(dict(trial=i,N=N,product_bits=N.bit_length(),mode=mode,status=status,
                             p=p if status=='FOUND' else '',q=q if status=='FOUND' else '',
                             checks=z.get('checks',''),indexed_span=z.get('indexed_span',''),
                             windows=z.get('windows',''),waves=z.get('waves',''),steps=z.get('steps',''),elapsed_s=z['elapsed_s']))
    (P/'smoothness_audit.json').write_text(json.dumps(audits,indent=2)+'\n')
    with (P/'results.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print('PASS witness hash, seed replay, 4 prime certificates, 10 exact neighbour decompositions, all recovered factors')
    for a in audits:
        print('INPUT',a['trial'],a['N'],'BITS',a['product_bits'],'p',a['p'],'q',a['q'],'largest prime factors',{k:v['largest_prime'] for k,v in a['neighbours'].items()})
    for r in rows:print(r)
if __name__=='__main__':main()

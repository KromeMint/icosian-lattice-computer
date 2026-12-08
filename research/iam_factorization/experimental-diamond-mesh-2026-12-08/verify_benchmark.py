"""Verify archived congruences and recursive prime certificates."""
import json,math
from pathlib import Path
from certify_results import verify
P=Path(__file__).resolve().parent
certs=json.loads((P/'factor_certificates.json').read_text())
assert all(c['n']==int(n) and verify(c) for n,c in certs.items())
count=0;seen=set()
for p in P.glob('*.jsonl'):
    for line in p.read_text().splitlines():
        r=json.loads(line)
        if r.get('status')!='FACTOR':continue
        N,d,c=r['N'],r['factor'],r['cofactor']
        assert 1<d<N and d*c==N
        w=next((x.split() for x in r.get('stdout',[]) if x.startswith('WITNESS ')),None)
        assert w
        X,Y,D=map(int,w[1:4])
        assert (X*X-Y*Y)%N==0 and D==d and d in (math.gcd(X-Y,N),math.gcd(X+Y,N))
        assert str(d) in certs and str(c) in certs
        count+=1;seen|={d,c}
print('PASS',count,'factor outputs and squared-residue witnesses;',len(seen),'distinct exactly certified prime factors')

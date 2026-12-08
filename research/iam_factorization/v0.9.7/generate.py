"""First-accepted rough prime products; no closure-rank tests or filtering."""
import json,random,secrets,hashlib
from pathlib import Path
from sympy import isprime,factorint
P=Path(__file__).resolve().parent
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
PLAN=[(32,2**11,1024,128,2**15,100),(56,2**20,2**18,2**16,2**32,1),(64,2**22,2**19,2**17,2**34,1)]
def generate(seed):
    rng=random.Random(seed);public=[];witness=[];seen=set()
    def prime(bits):
        while True:
            x=rng.getrandbits(bits)|(1<<(bits-1))|1
            if isprime(x):return x
    for bits,T,W,F,B,count in PLAN:
        for k in range(count):
            attempts=0
            while True:
                p,q=sorted((prime(bits),prime(bits)));attempts+=1
                if p==q or p*q in seen:continue
                fs=[sorted((int(a),int(b)) for a,b in factorint(x).items()) for x in (p-1,p+1,q-1,q+1,q-p)]
                if min(max(a for a,b in z) for z in fs)>T:break
            seen.add(p*q);name=f'rough{bits}_{k:03}'
            public.append(dict(id=name,N=p*q,factor_bits=bits,threshold=T,lift_width=W,fold_width=F,max_gaps=B))
            witness.append(dict(id=name,p=p,q=q,draws=attempts,factorizations=fs))
    truth=dict(seed=seed,witnesses=witness)
    return dict(samples=public,commitment=hashlib.sha256(canonical(truth)).hexdigest(),known_controls=[dict(id='known127',N=108983444989636181744059615669136345819,lift_width=2**19,fold_width=2**17,max_gaps=2**34)]),truth
if __name__=='__main__':
    from sys import argv
    output=P/'inputs.json';sealed=Path(argv[1])
    if output.exists() or sealed.exists():raise SystemExit('refusing overwrite')
    pub,wit=generate(secrets.randbits(128))
    output.write_text(json.dumps(pub,indent=2)+'\n');sealed.write_text(json.dumps(wit,indent=2)+'\n')
    print('commitment',pub['commitment'])
    for c in pub['samples'][-2:]:print(c)

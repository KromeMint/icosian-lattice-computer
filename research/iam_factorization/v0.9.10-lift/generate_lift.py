import json,random,secrets,hashlib,math,sys
from pathlib import Path
from sympy import isprime,primerange
from envelope import product
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
seed=secrets.randbits(128);rng=random.Random(seed);seen=set();rows=[];truth=[]
def prime(b):
    while True:
        p=rng.getrandbits(b)|(1<<(b-1))|1
        if isprime(p):return p
for b,T,W,width,count in [(24,512,256,64,64),(72,2**18,2**16,2**14,1),(96,2**18,2**16,2**14,1)]:
    P=product(int(p) for p in primerange(2,T+1))
    def rough(x):
        while (d:=math.gcd(x,P))>1:x//=d
        return x
    for i in range(count):
        draws=0
        while True:
            p,q=sorted([prime(b),prime(b)]);draws+=1
            if p==q or p*q in seen:continue
            rr=[rough(x) for x in (p-1,p+1,q-1,q+1,q-p)]
            if min(rr)>1:break
        seen.add(p*q);tag=f'rough{b*2}_{i}'
        rows.append(dict(id=tag,N=p*q,bits=(p*q).bit_length(),threshold=T,lift_width=W,max_width=width))
        truth.append(dict(id=tag,p=p,q=q,draws=draws,rough_residuals=rr))
wit=dict(seed=seed,witnesses=truth)
control=json.loads(Path('../iam-factorization-v0_9_9-twin/inputs.json').read_text())
out=dict(samples=rows,replay=[dict(id=x['id'],N=x['N'],bits=x['bits'],lift_width=256,max_width=64) for x in control['samples'][:-1]],
         known_controls=[dict(id=x['id'],N=x['N'],bits=x['bits'],lift_width=2**16,max_width=2**14) for x in control['known_controls']],
         commitment=hashlib.sha256(canonical(wit)).hexdigest(),
         protocol='all 21 pairs; small W256 square64 vs diagonal4096 and diagonal64; large W65536 square16384 all pairs; 120s timeout per wide input')
Path('inputs.json').write_text(json.dumps(out,indent=2)+'\n');Path(sys.argv[1]).write_text(json.dumps(wit,indent=2)+'\n')
print(out['commitment'],rows[-2:])

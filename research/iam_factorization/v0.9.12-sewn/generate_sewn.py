"""Public first-accepted rough inputs, witness manifest stored separately."""
import json,random,secrets,hashlib,math,sys
from pathlib import Path
from sympy import isprime,primerange
from envelope import product
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def generate(seed):
    rng=random.Random(seed);seen=set();rows=[];truth=[]
    def prime(b):
        while True:
            p=rng.getrandbits(b)|(1<<(b-1))|1
            if isprime(p):return p
    for b,T,W,width,count in [(24,512,256,64,64),(72,2**18,2**16,2**14,1)]:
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
    old=Path('../iam-factorization-v0_9_10-lift')
    if not old.exists():old=Path('../v0.9.10-lift')
    control=json.loads((old/'inputs.json').read_text())
    wit=dict(seed=seed,witnesses=truth)
    out=dict(samples=rows,replay=control['replay'],replay2=control['samples'][:-2],wide_replays=control['samples'][-2:],commitment=hashlib.sha256(canonical(wit)).hexdigest(),protocol='28 single classes and 35 motif pairs. Small: independent single and pair, prefix21 and full35; new fresh prior 21 pair reference and 34 single reference. Wide: combined 28+35 at W65536 axis16384; no timeout.')
    return out,wit
if __name__=='__main__':
    out,wit=generate(secrets.randbits(128))
    assert not Path('inputs.json').exists()
    Path('inputs.json').write_text(json.dumps(out,indent=2)+'\n');Path(sys.argv[1]).write_text(json.dumps(wit,indent=2)+'\n')
    print(out['commitment'],out['samples'][-1])

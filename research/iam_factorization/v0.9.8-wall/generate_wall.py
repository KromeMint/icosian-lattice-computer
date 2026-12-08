"""Fresh first-accepted non-smooth products. Strict roughness predicate via primorial.
No rank/closure-dependent selection. Witness file is outside the public benchmark directory."""
import hashlib,json,random,secrets,sys,math
from pathlib import Path
from sympy import isprime,primerange
P=Path(__file__).resolve().parent
THRESHOLD=2**22
PLAN=[(68,1),(72,2),(80,1),(96,1)]
A=dict(lift_width=2**19,fold_width=2**17,max_gaps=2**34,timeout_s=120,as_gib=2)
B=dict(lift_width=2**20,fold_width=2**18,max_gaps=2**36,timeout_s=240,as_gib=3)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def prod(xs):
    xs=list(xs)
    while len(xs)>1:xs=[xs[i]*xs[i+1] if i+1<len(xs) else xs[i] for i in range(0,len(xs),2)]
    return xs[0] if xs else 1
def rough(x,P0):
    "Exact T-smooth part removed by repeated gcd with product of primes <=T."
    while (d:=math.gcd(x,P0))>1:x//=d
    return x
def generate(seed):
    P0=prod(int(p) for p in primerange(2,THRESHOLD+1));rng=random.Random(seed)
    public=[];truth=[];seen=set()
    def prime(bits):
        while True:
            p=rng.getrandbits(bits)|(1<<(bits-1))|1
            if isprime(p):return p
    for bits,count in PLAN:
        for i in range(count):
            draws=0
            while True:
                p,q=sorted([prime(bits),prime(bits)]);draws+=1
                if p==q or p*q in seen:continue
                values=[p-1,p+1,q-1,q+1,q-p]
                residuals=[rough(x,P0) for x in values]
                if min(residuals)>1:break
            seen.add(p*q);tag=f'rough{bits*2}_{i}'
            public.append(dict(id=tag,N=p*q,bits=(p*q).bit_length(),factor_bits=bits,threshold=THRESHOLD))
            truth.append(dict(id=tag,p=p,q=q,draws=draws,rough_residuals=residuals))
    w=dict(seed=seed,witnesses=truth)
    return dict(schema='iam-wall-v1',baseline='7dbc6094dd88e207cab63ad4c0b9d2c94ac1e074',samples=public,
                tier_A=A,tier_B=B,advance_rule='Run all A; replay earliest UNKNOWN in A at B. If no UNKNOWN, no replay. Time/process limits are not UNKNOWN.',parallel_A=3,
                commitment=hashlib.sha256(canonical(w)).hexdigest()),w
if __name__=='__main__':
    p=P/'inputs.json';w=Path(sys.argv[1])
    assert not p.exists() and not w.exists()
    a,b=generate(secrets.randbits(128));p.write_text(json.dumps(a,indent=2)+'\n');w.write_text(json.dumps(b,indent=2)+'\n')
    print('public inputs',a)

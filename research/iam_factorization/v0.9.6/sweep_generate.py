"""Preregister rough balanced random 24-bit primes, no rank-based selection."""
import json,random,secrets,hashlib
from pathlib import Path
from sympy import isprime,factorint
P=Path(__file__).resolve().parent

def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
def generate(seed):
    rng=random.Random(seed);rows=[];truth=[];seen=set();attempts=0
    def prime():
        while True:
            x=rng.randrange(2**23,2**24)|1
            if isprime(x):return x
    while len(rows)<100:
        p,q=sorted([prime(),prime()]);attempts+=1
        if p==q or p*q in seen:continue
        values=[p-1,p+1,q-1,q+1,q-p]
        rough=[int(max(factorint(x))) for x in values]
        if min(rough)<=512:continue
        seen.add(p*q);rows.append({'id':len(rows),'N':p*q});truth.append({'p':p,'q':q,'largest_prime_factors':rough})
    witness=dict(seed=seed,attempts=attempts,witnesses=truth)
    return dict(samples=rows,lift_width=256,fold_width=64,per_arm_cap=4096,scalar_total_cap=20480,threshold=512,commitment=hashlib.sha256(canonical(witness)).hexdigest()),witness
if __name__=='__main__':
    public,witness=generate(secrets.randbits(128))
    (P/'sweep_inputs.json').write_text(json.dumps(public,indent=2)+'\n')
    d=P.parent/'v096_sealed';d.mkdir(exist_ok=True)
    (d/'sweep_witnesses.json').write_text(json.dumps(witness,indent=2)+'\n')

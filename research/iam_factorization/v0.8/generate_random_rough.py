"""Random 56-bit primes. Reject ONLY the explicit non-smoothness criterion.
No ratio, product-bit, weighted cell, or solver feedback selection."""
from random import Random
from secrets import randbits
from pathlib import Path
from hashlib import sha256
from sympy import isprime,factorint
from rough_inputs import certify,verify_prime
from math import prod
import json
K=56;B=100000
def prime(rng,k):
    count=0
    while True:
        p=(1<<(k-1))|(rng.getrandbits(k-2)<<1)|1;count+=1
        if isprime(p):return p,count
def draw(rng):
    p,a=prime(rng,K);q,b=prime(rng,K)
    while p==q:q,c=prime(rng,K);b+=c
    p,q=sorted((p,q))
    values={'p-1':p-1,'p+1':p+1,'q-1':q-1,'q+1':q+1,'q-p':q-p}
    facts={str(k):{str(int(f)):int(e) for f,e in factorint(v).items()} for k,v in values.items()}
    largest={k:max(map(int,fs)) for k,fs in facts.items()}
    return dict(p=p,q=q,N=p*q,attempts=[a,b],decompositions=facts,largest=largest,accepted=all(x>B for x in largest.values()))
def main():
    assert not Path('blind_input.json').exists(),'No reselection'
    seed=randbits(256);rng=Random(seed);rows=[]
    while True:
        x=draw(rng);rows.append(x)
        if x['accepted']:break
    x['certificates']={str(p):certify(p) for p in set([x['p'],x['q'],*x['largest'].values()])}
    assert all(verify_prime(int(p),c) for p,c in x['certificates'].items())
    w=(json.dumps(dict(seed=str(seed),K=K,B=B,draws=rows),indent=2)+'\n').encode()
    Path('witnesses.json').write_bytes(w)
    Path('witness_commitment.txt').write_text(sha256(w).hexdigest()+'  witnesses.json\n')
    r=dict(N=x['N'],k=K,product_bits=x['N'].bit_length(),draw_count=len(rows),smoothness_bound=B)
    Path('blind_input.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r,'sha256',sha256(w).hexdigest(),flush=True)
if __name__=='__main__':main()

"""Two independent random 52-bit prime pairs, no shape or smoothness screen.
Random seed from OS entropy. Reject only nonprimes; distinct factors required.
The seed and factor witnesses are revealed after the blind test."""
from pathlib import Path
from random import Random
from secrets import randbits
from hashlib import sha256
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from rough_inputs import certify,verify_prime
from sympy import isprime

def sample(rng,k):
    count=0
    while True:
        p=(1<<(k-1)) | (rng.getrandbits(k-2)<<1) | 1
        count+=1
        if isprime(p):return p,count

def main():
    assert not Path('blind_inputs.json').exists(), 'No reselection'
    seed=randbits(256);rng=Random(seed);rows=[]
    for i in range(2):
        k=52;p,c=sample(rng,k);q,d=sample(rng,k)
        while q==p:q,n=sample(rng,k);d+=n
        p,q=sorted((p,q));w={str(v):certify(v) for v in (p,q)}
        assert all(verify_prime(v,w[str(v)]) for v in (p,q))
        rows.append(dict(trial=i,k=k,N=p*q,p=p,q=q,attempts=[c,d],certificate=w))
    witness=(json.dumps(dict(seed=str(seed),rows=rows),indent=2)+'\n').encode()
    Path('witnesses.json').write_bytes(witness)
    inputs=[{key:r[key] for key in ('trial','k','N')} for r in rows]
    Path('blind_inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    Path('witness_commitment.txt').write_text(sha256(witness).hexdigest()+'  witnesses.json\n')
    print(json.dumps(inputs,indent=2))
    print('Witness SHA256:',sha256(witness).hexdigest())
if __name__=='__main__':main()

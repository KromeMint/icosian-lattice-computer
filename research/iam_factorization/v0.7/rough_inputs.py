"""Reproducible non-smooth inputs. SymPy is used for generation only;
recursive Lucas certificates have a standard-library-only verifier."""
from random import Random
from math import gcd,prod
from pathlib import Path
import json

def verify_prime(n, cert):
    if n==2:return cert=={}
    if n<3 or n%2==0:return False
    try:
        a=cert['witness']; fs=cert['factors']
        return (1<a<n and len({q for q,e,c in fs})==len(fs)
                and all(q<n and e>0 and verify_prime(q,c) for q,e,c in fs)
                and prod(q**e for q,e,c in fs)==n-1
                and pow(a,n-1,n)==1
                and all(gcd(pow(a,(n-1)//q,n)-1,n)==1 for q,e,c in fs))
    except (KeyError,TypeError,ValueError):return False

def certify(n):
    from sympy import factorint
    if n==2:return {}
    fs=[(int(q),int(e),certify(int(q))) for q,e in sorted(factorint(n-1).items())]
    for a in range(2,n):
        if pow(a,n-1,n)==1 and all(gcd(pow(a,(n-1)//q,n)-1,n)==1 for q,e,c in fs):
            c=dict(witness=a,factors=fs);assert verify_prime(n,c);return c
    raise ValueError('not prime')

def generate():
    from sympy import isprime,factorint
    rng=Random(2026120706)
    rows=[]
    for k in (40,48,52):
        for trial in range(2):
            ps=[];attempts=[]
            for side in range(2):
                count=0
                while True:
                    t=rng.randrange(((1<<(k-1))+12)//12,((1<<k)+1)//12)
                    p=12*t-1;r=6*t-1;count+=1
                    if p in ps or not (isprime(t) and isprime(r) and isprime(p)):continue
                    assert p.bit_length()==k
                    ps.append(p);attempts.append(count);break
            p,q=sorted(ps)
            facts={str(v):certify(v) for x in (p,q) for v in (x,(x-1)//2,(x+1)//12)}
            diff=q-p;diff_factors={str(a):int(b) for a,b in factorint(diff).items()}
            assert prod(int(a)**b for a,b in diff_factors.items())==diff
            row=dict(k=k,trial=trial,N=p*q,p=p,q=q,attempts=attempts,certificate=facts,
                difference_factors=diff_factors,ratio=q/p)
            rows.append(row)
            print(k,trial,p*q,p,q,'attempts',attempts,'diff',diff_factors,flush=True)
    Path('rough_inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
    # Blind worker receives only public N and width.
    Path('blind_inputs.json').write_text(json.dumps([{z:r[z] for z in ('k','trial','N')} for r in rows],indent=2)+'\n')

def check():
    rows=json.loads(Path('rough_inputs.json').read_text())
    for r in rows:
        p,q,N,k=[r[z] for z in ('p','q','N','k')]
        assert p*q==N and p<q and p.bit_length()==q.bit_length()==k
        for x in (p,q):
            assert x%12==11
            for n in (x,(x-1)//2,(x+1)//12):assert verify_prime(n,r['certificate'][str(n)])
            assert (x-1)//2 > (1<<(k-3)) and (x+1)//12 > (1<<(k-5))
    print('PASS:',len(rows),'semiprimes;',len(rows)*6,'recursive primality certificates')
if __name__=='__main__':
    import sys
    if '--generate' in sys.argv:generate()
    check()

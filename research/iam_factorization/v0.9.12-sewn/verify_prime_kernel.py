"""Finite tests; truth is computed here, never in the discovery kernel."""
import json,random,copy
from collections import Counter
from math import isqrt
from sympy import nextprime,isprime,jacobi_symbol
from golden import fib_pair,epsilon,shift,normalize
from prime_kernel import run,screen,verify_certificate,proper,jacobi

def valid(n,prime,r):
    assert r['N']==n
    if r['status']=='PRIME':
        assert prime,(n,r)
        if r['method']=='sewn_order_certificate':
            c=r['certificate'];assert verify_certificate(c)
            bad=copy.deepcopy(c);bad['L']+=1;assert not verify_certificate(bad)
    elif r['status']=='FACTOR':assert not prime and proper(r['factor'],n) and r['factor']*r['cofactor']==n
    elif r['status']=='COMPOSITE_WITNESS':assert not prime
    else:assert r['status']=='UNRESOLVED'
    if prime:assert r['screen']['status'] in ('PRIME','UNRESOLVED')

def main():
    out={};counts=Counter();pseudoprimes=[];profiles=[]
    for n in range(2,10001):
        truth=all(n%d for d in range(2,isqrt(n)+1))
        r=run(n);valid(n,truth,r)
        counts['prime' if truth else 'composite',r['status'],r['method']]+=1
        if n%2 and n%5 and not truth and fib_pair(n-epsilon(n),n)[0]==0:pseudoprimes.append(dict(N=n,result=r))
        if truth and len(profiles)<200:
            p=run(n,profile=True)['prime_profile']
            # independently enumerate the projective action, not just formula.
            unseen=set(range(n))|{None};lengths=[]
            while unseen:
                r0=next(iter(unseen));v=(0,1) if r0 is None else (1,r0);size=0
                while True:
                    u,_=normalize(v,n,0);assert u in unseen
                    unseen.remove(u);size+=1;v=shift(v,n)
                    u,_=normalize(v,n,0)
                    if u==r0:break
                lengths.append(size)
            fixed=lengths.count(1);nonfixed=[l for l in lengths if l>1]
            assert fixed==p['fixed'] and len(nonfixed)==p['orbits'] and all(l==p['rank'] for l in nonfixed)
            profiles.append(p)
    out['exhaustive_2_to_10000']=[dict(truth=k[0],status=k[1],method=k[2],count=v) for k,v in sorted(counts.items())]
    out['first_200_prime_profiles']=profiles
    print('EXHAUSTIVE',dict(counts),flush=True)
    print('PASS first 200 projective orbit profiles',flush=True)
    for n in range(10001,100001,2):
        if n%5 and not isprime(n) and fib_pair(n-epsilon(n),n)[0]==0:
            r=run(n);valid(n,False,r);pseudoprimes.append(dict(N=n,result=r))
    out['golden_pseudoprimes_through_100000']=pseudoprimes
    print('GOLDEN PSEUDOPRIMES',len(pseudoprimes),Counter(x['result']['method'] for x in pseudoprimes),flush=True)
    rng=random.Random(20261208);wide=[]
    for bits in (48,64,96,128,192,256):
        for i in range(12):
            n=int(nextprime(rng.getrandbits(bits-1)|(1<<(bits-1))))
            p=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
            q=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
            for truth,x in ((True,n),(False,p*q)):
                r=run(x);valid(x,truth,r);wide.append(dict(bits=bits,truth=truth,result=r))
        print('WIDE',bits,Counter((x['truth'],x['result']['status']) for x in wide if x['bits']==bits),flush=True)
    out['wide']=wide
    manifest=json.load(open('inputs.json'));rough=[]
    for kind in ('replay','replay2','samples','wide_replays'):
        for row in manifest[kind]:
            n=row['N'];r=run(n);valid(n,False,r);rough.append(dict(batch=kind,id=row['id'],result=r))
    out['rough_manifest']=rough
    print('ROUGH',len(rough),Counter(x['result']['status'] for x in rough),flush=True)
    special=[561,1105,1729,2465,2821,6601,3215031751,3825123056546413051,101**2,1009**3,2**127-1]
    out['special']=[]
    for n in special:
        truth=bool(isprime(n));r=run(n);valid(n,truth,r);out['special'].append(dict(truth=truth,result=r))
    # Test optional inherited proof fallback and factoring path.
    n=1009;r=run(n,proof_trial_bound=2,golden_width=64);valid(n,True,r);assert r['status']=='PRIME'
    out['fallback']=r
    n=manifest['replay'][0]['N'];r=run(n,mode='factor');valid(n,False,r);assert r['status']=='FACTOR';out['factor_mode']=r
    for n in range(3,400,2):
        for a in range(-20,21):assert jacobi(a,n)==int(jacobi_symbol(a,n))
    print('PASS independent Jacobi, certificate corruption, fallback and factor mode',flush=True)
    json.dump(out,open('prime_tests.json','w'),separators=(',',':'))
if __name__=='__main__':main()

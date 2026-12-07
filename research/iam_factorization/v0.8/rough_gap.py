"""Additional predeclared triple-rough stress test: two-sided prime
neighbours AND a prime cofactor in the gap. Ratio >=8/5."""
from pathlib import Path
from random import Random
from rough_inputs import certify,verify_prime
import json,sys

def generate():
    from sympy import isprime
    k=48;rng=Random(2026120748)
    # Choose smaller prime in lower part of the width interval, so the
    # ratio restriction is feasible. No solver feedback.
    a=(1<<(k-1));b=(1<<k)-1
    count=0
    while True:
        t=rng.randrange((a+12)//12,(b*5//8+1)//12)
        p=12*t-1;count+=1
        if isprime(t) and isprime(6*t-1) and isprime(p):break
    n=0
    while True:
        u=rng.randrange(((8*p+4)//5+12)//12,(b+1)//12)
        q=12*u-1;n+=1
        if (q-p)%24:continue
        g=(q-p)//24
        if all(isprime(x) for x in (u,6*u-1,q,g)):break
    N=p*q;certs={str(x):certify(x) for x in (p,q,t,6*t-1,u,6*u-1,g)}
    row=dict(k=k,trial=0,N=N,p=p,q=q,gap_cofactor=g,gap_multiplier=24,
             attempts=[count,n],certificate=certs)
    check(row)
    Path('rough_gap_input.json').write_text(json.dumps(row,indent=2)+'\n')
    Path('rough_gap_blind.json').write_text(json.dumps({z:row[z] for z in ('N','k','trial')})+'\n')
    print('TRIPLE ROUGH',N,p,q,g,'ratio',q/p,'attempts',count,n,flush=True)

def check(row):
    p,q,k,N,g=[row[z] for z in ('p','q','k','N','gap_cofactor')]
    assert p*q==N and p.bit_length()==q.bit_length()==k and q*5>=8*p
    assert q-p==24*g and p%12==q%12==11
    for x in (p,q,(p-1)//2,(q-1)//2,(p+1)//12,(q+1)//12,g):
        assert verify_prime(x,row['certificate'][str(x)])

def run():
    from progressive_projection import search
    from benchmark_fresh import P24
    from smooth_controls import stage1
    from brent_control import brent
    from progressive import search as baseline
    r=json.loads(Path('rough_gap_blind.json').read_text());N,k=r['N'],r['k']
    mode=sys.argv[1]
    if mode in ('paired','promise','atlas'):
        f=baseline if mode=='atlas' else search
        a=f(N,k,Q=31,primes=P24,fold=4,base_index=1<<10,max_total_span=1<<44,index_cap=1<<35,identity=False,**({} if mode=='atlas' else {'promise':mode=='promise'}))
    elif mode=='brent':a=brent(N,40_000_000)
    else:raise ValueError(mode)
    Path('gap_'+mode+'.json').write_text(json.dumps(dict(**r,mode=mode,**a),indent=2)+'\n')
    print(mode,a['status'],a.get('checks',a.get('steps')),a.get('indexed_span'),a['elapsed_s'],flush=True)
if __name__=='__main__':
    if '--generate' in sys.argv:generate()
    elif '--check' in sys.argv:check(json.loads(Path('rough_gap_input.json').read_text()));print('PASS 7 recursive certificates')
    else:run()

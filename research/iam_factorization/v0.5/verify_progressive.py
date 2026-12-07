from random import Random
from progressive import search
def run():
    rng=Random(7120);n=0
    for k in range(2,10):
        L,H=1<<(k-1),(1<<k)-1
        Ns={rng.randrange(L*L,H*H+1)|1 for _ in range(20)}
        Ns.update((rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1) for _ in range(10))
        for N in Ns:
            want=[(p,N//p) for p in range(L,H+1) if N%p==0 and p<=N//p<=H]
            for identity in (False,True):
                r=search(N,k,Q=5,primes=(7,11,13),base_index=3,fold=2,fold_min=1,identity=identity)
                if want:
                    assert r['status']=='FOUND' and r['factors'][0] in want,(N,r,want)
                else:assert r['status']=='EXACT' and not r['factors'],(N,r,want)
                # For each stream, intervals must be consecutive, disjoint.
                last={}
                for rec in r['records']:
                    key=(rec['m'],rec['n'],rec['identity'])
                    if key in last:assert rec['lo']==last[key]+1
                    last[key]=rec['hi']
                n+=1
    N=157517198518781*246431069772761
    assert search(N,48,max_windows=0)['status']=='UNKNOWN_WINDOW_BUDGET'
    assert search(N,48,max_total_span=0)['status']=='UNKNOWN_SPAN_BUDGET'
    print('PASS',n,'progressive support/first-factor controls; disjoint windows and budget status')
if __name__=='__main__':run()

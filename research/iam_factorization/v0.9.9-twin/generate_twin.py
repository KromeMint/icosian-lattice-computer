"""First accepted rough random products; no rank-dependent selection."""
import json,random,secrets,hashlib,math,sys
from pathlib import Path
from sympy import isprime,primerange
P=Path(__file__).resolve().parent
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def prod(xs):
    a=list(xs)
    while len(a)>1:a=[a[i]*a[i+1] if i+1<len(a) else a[i] for i in range(0,len(a),2)]
    return a[0] if a else 1
def generate(seed):
    rng=random.Random(seed);rows=[];truth=[];seen=set()
    def prime(b):
        while True:
            p=rng.getrandbits(b)|(1<<(b-1))|1
            if isprime(p):return p
    for b,T,W,F,B,count in [(24,512,256,64,4096,64),(72,2**18,2**16,2**14,2**28,1)]:
        P0=prod(int(p) for p in primerange(2,T+1))
        def rough(x):
            while (d:=math.gcd(x,P0))>1:x//=d
            return x
        for i in range(count):
            draws=0
            while True:
                p,q=sorted([prime(b),prime(b)]);draws+=1
                if p==q or p*q in seen:continue
                rr=[rough(x) for x in (p-1,p+1,q-1,q+1,q-p)]
                if min(rr)>1:break
            seen.add(p*q);tag=f'rough{b*2}_{i}'
            rows.append(dict(id=tag,N=p*q,bits=(p*q).bit_length(),factor_bits=b,threshold=T,lift_width=W,fold_width=F,max_gaps=B))
            truth.append(dict(id=tag,p=p,q=q,draws=draws,rough_residuals=rr))
    wit=dict(seed=seed,witnesses=truth)
    known=[dict(id='known135',N=39070509147201233128099873457246262491117,bits=135,lift_width=2**16,fold_width=2**14,max_gaps=2**28),
           dict(id='known192',N=3895979922560971009633466508523517001619038678504121811597,bits=192,lift_width=2**16,fold_width=2**14,max_gaps=2**28)]
    return dict(samples=rows,known_controls=known,commitment=hashlib.sha256(canonical(wit)).hexdigest(),
                protocol='all 34 trace classes, paired native order; small controls original 8 at same per-arm cap and scalar at 34B; wide twin only'),wit
if __name__=='__main__':
    out=P/'inputs.json';wit=Path(sys.argv[1]);assert not out.exists() and not wit.exists()
    a,b=generate(secrets.randbits(128));out.write_text(json.dumps(a,indent=2)+'\n');wit.write_text(json.dumps(b,indent=2)+'\n')
    print('commitment',a['commitment'],'fresh wide',a['samples'][-1])

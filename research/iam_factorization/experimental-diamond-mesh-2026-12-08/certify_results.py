"""Post-run independent exact arithmetic certificate, separate from solver.
SymPy bounded factorint/isprime only propose certificate branches.
Verification uses integer arithmetic and recursion, not a prime oracle.
"""
import json,sys,math
from functools import lru_cache
from pathlib import Path
P=Path(__file__).resolve().parent
def trpow(t,k,n):
    x,y=2%n,t%n
    for bit in bin(k)[2:]:
        a=(x*y-t)%n
        x,y=(a,(y*y-2)%n) if bit=='1' else ((x*x-2)%n,a)
    return x
@lru_cache(None)
def prove(n):
    import sympy
    if n<10000:
        if n>=2 and all(n%d for d in range(2,math.isqrt(n)+1)):return {'n':n,'base':True}
        return None
    if not sympy.isprime(n):return None
    # select only independently proved prime components of n-1
    res=sympy.factorint(n-1,limit=30000)
    L=1;terms=[]
    for q,e in sorted(res.items(),reverse=True):
        q,e=int(q),int(e)
        c=prove(q)
        if not c:continue
        for a in range(2,100):
            if pow(a,n-1,n)==1 and math.gcd(pow(a,(n-1)//q,n)-1,n)==1:
                terms.append({'q':q,'e':e,'a':a,'child':c});L*=q**e;break
        if L*L>n:return {'n':n,'terms':terms,'L':L}
    E=n+1;known=[]
    for q,e in sorted(sympy.factorint(E,limit=100000).items(),reverse=True):
        q,e=int(q),int(e)
        c=prove(q)
        if c:known.append((q,e,c))
    for t in range(3,100):
        if math.gcd(t*t-4,n)!=1 or trpow(t,E,n)!=2:continue
        L=1;terms=[]
        for q,e,c in known:
            if math.gcd(trpow(t,E//q,n)-2,n)==1:
                terms.append({'q':q,'e':e,'child':c});L*=q**e
            if (L-1)**2>n:return {'n':n,'terms':terms,'L':L,'trace':t}
    return None

def verify(c):
    n=c['n']
    if c.get('base'):return 2<=n<10000 and all(n%d for d in range(2,math.isqrt(n)+1))
    seen=set();L=1;trace=c.get('trace');E=n+1 if trace is not None else n-1
    if trace is not None and (math.gcd(trace*trace-4,n)!=1 or trpow(trace,E,n)!=2):return False
    for t in c['terms']:
        q,e=t['q'],t['e']
        if q in seen or q>=n or e<1 or E%q**e or E%q**(e+1)==0 or t['child']['n']!=q or not verify(t['child']):return False
        if trace is None:
            a=t['a']
            if pow(a,E,n)!=1 or math.gcd(pow(a,E//q,n)-1,n)!=1:return False
        elif math.gcd(trpow(trace,E//q,n)-2,n)!=1:return False
        seen.add(q);L*=q**e
    return L==c['L'] and ((L-1)**2 if trace is not None else L*L)>n
if __name__=='__main__':
    vals=set()
    for path in P.glob('*.jsonl'):
        for line in path.read_text().splitlines():
            x=json.loads(line)
            if x['status']=='FACTOR':
                assert x['factor']*x['cofactor']==x['N'];vals|={x['factor'],x['cofactor']}
    out={};miss=[]
    for n in sorted(vals):
        c=prove(n)
        if c:
            assert verify(c);out[str(n)]=c;print('PROVEN',n,flush=True)
        else:miss.append(n);print('UNRESOLVED',n,flush=True)
    (P/'factor_certificates.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print('PROVEN',len(out),'of',len(vals),'miss',miss)

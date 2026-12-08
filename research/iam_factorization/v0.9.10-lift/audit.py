"""Post-run audit: independent full quaternion witness and sample commitments."""
import json,math,hashlib
from pathlib import Path
from sympy import isprime,primerange
from rectangle import pairs
from carrier import mul,add,sub
from envelope import product
P=Path(__file__).resolve().parent
def load(p):return json.loads(Path(p).read_text())
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
fresh=load(P/'witnesses.json');oldpath=P.parent/'v0.9.9-twin/witnesses.json';old=load(oldpath if oldpath.exists() else P.parent/'iam-factorization-v0_9_9-twin/witnesses.json')
pub=load(P/'inputs.json')
assert hashlib.sha256(canonical(fresh)).hexdigest()==pub['commitment']
def witness(N,pair,e,f):
    def m(a,b):return tuple(x%N for x in mul(a,b))
    def A(a,b):return tuple(x%N for x in add(a,b))
    def S(a,b):return tuple(x%N for x in sub(a,b))
    def qmul(x,y):
        s,b,c,d=x;t,i,j,k=y
        return (S(S(S(m(s,t),m(b,i)),m(c,j)),m(d,k)),
            A(A(S(m(s,i),m(d,j)),m(b,t)),m(c,k)),
            A(S(A(m(s,j),m(c,t)),m(b,k)),m(d,i)),
            A(A(S(m(s,k),m(c,i)),m(b,j)),m(d,t)))
    def norm(x):a,b=x;return (a*a+a*b-b*b)%N
    def inv(x):a,b=x;u=pow(norm(x),-1,N);return (a+b)*u%N,-b*u%N
    def trace(q,k):
        z=(0,0)
        for a in q:z=A(z,m(a,a))
        eta=tuple(m(x,inv(z)) for x in qmul(q,q))
        r=((1,0),(0,0),(0,0),(0,0))
        for bit in bin(k)[2:]:
            r=qmul(r,r)
            if bit=='1':r=qmul(r,eta)
        return A(r[0],r[0])
    t=S(trace(pair['A'][2],e),trace(pair['B'][2],f))
    return math.gcd(norm(t),N),t
M=math.lcm(*range(1,257));ct=0;out=[]
for name,truth in [('replay',old),('fresh',fresh)]:
    w={x['id']:x for x in truth['witnesses']}
    for row in load(P/f'{name}.json'):
        r=row['rect'];p,q=w[row['id']]['p'],w[row['id']]['q'];assert p*q==r['N'] and isprime(p) and isprime(q)
        for arm in ('rect','diagonal_matched','diagonal_axis'):
            a=row[arm]
            if a['status']=='FACTOR':assert sorted((a['factor'],a['cofactor']))==sorted((p,q))
        if r['status']!='FACTOR':continue
        assert r['method']=='rectangle'
        i,j=r['i'],r['j'];d,t=witness(r['N'],pairs()[r['pair']],M*i,M*j)
        assert d==r['factor'];ct+=1
        out.append(dict(batch=name,id=row['id'],N=r['N'],pair=r['pair'],i=i,j=j,trace_difference=t,gcd=d))
print('PASS',ct,'independent full quaternion witness gcds; all small factor products and primality; fresh truth commitment')
(P/'witness_audit.json').write_text(json.dumps(out,indent=2)+'\n')

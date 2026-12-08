"""Check cross-trace GCD witness independently using full quaternion powers."""
import json,math
from pathlib import Path
from cross_phase import pairs
from carrier import mul,add,sub
from envelope import events_through,product
P=Path(__file__).resolve().parent;wit=json.loads((P/'witnesses.json').read_text())
w={a['id']:a for a in wit['witnesses']}
def witness(N,pair,e):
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
    def trace(q):
        z=(0,0)
        for a in q:z=A(z,m(a,a))
        eta=tuple(m(x,inv(z)) for x in qmul(q,q))
        r=((1,0),(0,0),(0,0),(0,0))
        for bit in bin(e)[2:]:
            r=qmul(r,r)
            if bit=='1':r=qmul(r,eta)
        return A(r[0],r[0])
    return math.gcd(norm(S(trace(pair['A'][2]),trace(pair['B'][2]))),N)
rows=json.loads((P/'cross_small.json').read_text())
t=json.loads((P/'small_twin.json').read_text())
ct=0
for r in rows:
    p,q=w[r['id']]['p'],w[r['id']]['q'];assert p*q==r['N']
    if r['status']!='FACTOR':continue
    assert sorted([p,q])==sorted([r['factor'],r['cofactor']])
    assert r['method']=='cross_trace'
    M=product(p for _,p in events_through(r['lift_width']))
    assert witness(r['N'],pairs()[r['pair']],M*r['gap'])==r['factor'];ct+=1
print('PASS',ct,'cross factors and independent full quaternion witnesses')
r=json.loads((P/'cross_known192.json').read_text())
assert r['status']=='UNKNOWN' and all(a['status'] in ('IDENTICAL_LIFTED_TRACE','DEGENERATE') or a['prefix']==r['max_gaps'] for a in r['ledger'])
print('PASS 192-bit direct cross prefix ledger')

"""Independent full quaternion arithmetic for the disclosed diagnostic coordinate.
This is conditional witness verification, not blind factorization."""
import sys,json,math
from pathlib import Path
P=Path(__file__).resolve().parent
A=P.parent/'iam-factorization-v0_9_10-lift'
if not A.exists():A=P.parent/'v0.9.10-lift'
sys.path.insert(0,str(A))
from cross_phase import pairs
from carrier import mul,add,sub
from envelope import events_through,product
N=json.loads((P/'diagnostic143.json').read_text())['N']
best=min(json.loads((P/'lattice143.json').read_text()),key=lambda x:x['width'])
pair=pairs()[best['pair']]
M=product(l for _,l in events_through(65536))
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
def powered_trace(q,e):
    z=(0,0)
    for a in q:z=A(z,m(a,a))
    eta=tuple(m(x,inv(z)) for x in qmul(q,q))
    r=((1,0),(0,0),(0,0),(0,0))
    for bit in bin(e)[2:]:
        r=qmul(r,r)
        if bit=='1':r=qmul(r,eta)
    return A(r[0],r[0])
u=powered_trace(pair['A'][2],M*best['i'])
v=powered_trace(pair['B'][2],M*best['j'])
g=math.gcd(norm(S(u,v)),N)
assert 1<g<N and N%g==0
out=dict(N=N,pair=best['pair'],i=best['i'],j=best['j'],factor=g,cofactor=N//g,trace_A=u,trace_B=v,kind='conditional disclosed coordinate witness')
(P/'diagnostic_witness.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out),flush=True)

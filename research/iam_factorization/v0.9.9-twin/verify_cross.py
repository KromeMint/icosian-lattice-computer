"""Check the literal quaternion left/right displacement determinant."""
import random
from cross_phase import pairs
from sympy import primerange,sqrt_mod
rng=random.Random(90210)
def mul(a,b,p):
    w,x,y,z=a;r,s,t,u=b
    return ((w*r-x*s-y*t-z*u)%p,(w*s+x*r+y*u-z*t)%p,
        (w*t+y*r+z*s-x*u)%p,(w*u+z*r+x*t-y*s)%p)
def power(x,k,p):
    r=(1,0,0,0)
    while k:
        if k&1:r=mul(r,x,p)
        x=mul(x,x,p);k>>=1
    return r
def conj(x,p):return (x[0],)+tuple(-t%p for t in x[1:])
def rotor(q,p):
    n=sum(x*x for x in q)%p
    if not n:return None
    return tuple(x*pow(n,-1,p)%p for x in mul(q,q,p))
def det(a,p):
    A=[list(r) for r in a];d=1
    for i in range(4):
        j=next((j for j in range(i,4) if A[j][i]%p),None)
        if j is None:return 0
        if j!=i:A[i],A[j]=A[j],A[i];d=-d
        a=A[i][i]%p;d=d*a%p;v=pow(a,-1,p)
        for j in range(i+1,4):
            x=A[j][i]*v%p
            for k in range(i,4):A[j][k]=(A[j][k]-x*A[i][k])%p
    return d%p
ct=0
ps=[int(p) for p in primerange(101,2000) if sqrt_mod(5,p) is not None]
for _ in range(600):
    p=rng.choice(ps);phi=(int(sqrt_mod(5,p))+1)*pow(2,-1,p)%p;a=rng.choice(pairs());k=rng.randrange(1,100)
    A,B=[rotor(tuple((x+y*phi)%p for x,y in q),p) for s,D,q in (a['A'],a['B'])]
    if A is None or B is None:continue
    A,B=power(A,k,p),power(B,k,p)
    cols=[]
    for i in range(4):
        e=tuple(int(j==i) for j in range(4));v=mul(mul(A,e,p),conj(B,p),p)
        cols.append(tuple((x-y)%p for x,y in zip(v,e)))
    assert det(list(zip(*cols)),p)==(2*A[0]-2*B[0])**2%p;ct+=1
print('PASS',ct,'literal quaternion displacement determinants')

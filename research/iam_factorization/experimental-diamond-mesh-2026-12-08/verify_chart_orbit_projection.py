"""Independent integer verification of chart orbits and direction projection."""
from math import gcd, isqrt
from random import Random
from itertools import product
from sympy import isprime

def metric(v):
    x,y=v
    return (x-y)**2+16*(x+y)**2

def dot(v,w):
    x,y=v; u,t=w
    return (x-y)*(u-t)+16*(x+y)*(u+t)

def reduced(s,beta):
    u,v=(1,beta),(0,s)
    while True:
        if metric(v)<metric(u):u,v=v,u
        m=(2*dot(u,v)+metric(u))//(2*metric(u))
        if not m:return u,v
        w=tuple(b-m*a for a,b in zip(u,v))
        # A half-integer tie has equal norm: no need to oscillate.
        if metric(w)>=metric(v):return u,v
        v=w

def cyan(v):
    x,y=v
    if abs(x)>abs(y):x,y=y,x
    if y<0:x,y=-x,-y
    return x,y

def roots(s):return [z for z in range(1,s) if z*z%s==1]

def crt_roots(s):
    n=s;m=1;rr=[0];p=2
    while p*p<=n:
        if n%p:
            p+=1;continue
        pe=1
        while n%p==0:n//=p;pe*=p
        loc=[1]+([pe-1] if pe>2 else [])+([1+pe//2,pe//2-1] if p==2 and pe>=8 else [])
        rr=[a+m*((b-a)*pow(m,-1,pe)%pe) for a,b in product(rr,loc)];m*=pe;p+=1
    if n>1:
        rr=[a+m*((b-a)*pow(m,-1,n)%n) for a,b in product(rr,[1,n-1] if n>2 else [1])];m*=n
    assert m==s
    return sorted(rr)

def decode(P,Q,s,v):
    x,y=v;N=P*Q
    a,b=P%s,Q%s
    assert (b*x+a*y)%s==0
    alpha=((N-a*b)//s)*pow(a,-1,s)%s
    J=P*y-Q*x
    r=(a*y-b*x-s*alpha*x)%(s*s)
    assert J%(s*s)==r
    Z=P*y+Q*x
    assert Z%s==0
    z=Z//s
    D=(J*J+4*N*x*y)//(s*s)
    assert J*J+4*N*x*y==s*s*D and D==z*z
    assert (J+s*z)%(2*y)==0 and (s*z-J)%(2*x)==0
    assert ((J+s*z)//(2*y),(s*z-J)//(2*x))==(P,Q)

def normroot(t,s,g):
    e=int(pow(t%s,(s-1)//2,s)!=1)
    v=t*pow(g,-e,s*s)%(s*s)
    r=next(r for r in range(1,s) if r*r%s==v%s)
    k=((v-r*r)//s)*pow(2*r,-1,s)%s
    h=r+s*k
    assert h*h%(s*s)==v
    return h,e

def main():
    rng=Random(12202608)
    n_orbits=n_charts=n_transport=n_proj=n_dirs=n_root_pairs=0
    for s in range(32,181):
        zs=roots(s)
        assert zs==crt_roots(s)
        units=[a for a in range(1,s) if gcd(a,s)==1]
        for N in rng.sample(units,min(5,len(units))):
            remaining=set(min(a,N*pow(a,-1,s)%s) for a in units)
            n_charts+=len(remaining)
            while remaining:
                a=min(remaining);b=N*pow(a,-1,s)%s
                beta=-b*pow(a,-1,s)%s
                u,v=reduced(s,beta)
                assert abs(u[0]*v[1]-u[1]*v[0])==s
                members=set()
                for z in zs:
                    c,d=z*a%s,z*b%s
                    assert c*d%s==N and -d*pow(c,-1,s)%s==beta
                    flip=c>d
                    if flip:c,d=d,c
                    members.add(c)
                    for x,y in (u,v):
                        if flip:x,y=y,x
                        assert (d*x+c*y)%s==0
                        n_transport+=1
                    assert (-d*pow(c,-1,s)%s)==(pow(beta,-1,s) if flip else beta)
                assert min(members)==a and members<=remaining
                remaining-=members;n_orbits+=1
            if isprime(s):
                bound=(924*s+99)//100
                ym=isqrt(17*bound//64)
                dirs=[(x,y) for y in range(1,ym+1) for x in range(-y,y+1) if x and gcd(x,y)==1 and metric((x,y))<=bound]
                raw=set(dirs)
                for a in units:
                    b=N*pow(a,-1,s)%s
                    v,_=reduced(s,-b*pow(a,-1,s)%s)
                    assert 3*metric(v)**2<=256*s*s
                    assert v[0] and v[1] and gcd(*v)==1
                    assert cyan(v) in raw
                    n_dirs+=1
                # Exhaustive modular roots for a deterministic sample of directions.
                g=next(g for g in range(2,s) if pow(g,(s-1)//2,s)==s-1)
                nr,ne=normroot(-N,s,g)
                for x,y in rng.sample(dirs,min(100,len(dirs))):
                    rx,ex=normroot(x,s,g);ry,ey=normroot(y,s,g)
                    target=-4*N*x*y%(s*s);e=ex+ey+ne
                    expected=pow(target%s,(s-1)//2,s)==1
                    assert expected==(e%2==0)
                    if expected:
                        r=2*nr*rx*ry*pow(g,e//2,s*s)%(s*s)
                        assert r*r%(s*s)==target
                        assert r!=s*s-r
                        # For units, (R-r)(R+r)=0 modulo s² forces R=r or -r.
                    n_root_pairs+=1
        # Actual balanced factors, no smoothness assumption. Both orientations.
        for _ in range(15):
            P=rng.randrange(s+1,s*s//3)
            Q=rng.randrange(P+1,min(2*P,s*s))
            if gcd(P*Q,s)!=1:continue
            v,w=reduced(s,-Q*pow(P,-1,s)%s)
            for x,y in (v,w):
                if x and y:decode(P,Q,s,(x,y));n_proj+=1
                if x and y:decode(Q,P,s,(y,x));n_proj+=1
    # Fixed published verification points; not inputs to the solving engines.
    fixtures=[
        (241405684499497961147117463553673,433494437,13805698234401251,17485945324949923),
        (3635109094984246456583362077846829,433494437,53074979988099911,68490070006607339),
        (745720648170619433416686515192519801,1134903170,669348009120534101,1114100046626615701),
        (12546422081794445518005409622158652477,2971215073,2927069280025699399,4286342713994213723),
    ]
    for N,s,P,Q in fixtures:
        assert P*Q==N and isprime(P) and isprime(Q)
        v,w=reduced(s,-Q*pow(P,-1,s)%s)
        for d in (v,w):
            if all(d):decode(P,Q,s,d);n_proj+=1
    print(f'PASS: {n_orbits} disjoint orbit classes; {n_charts} unordered charts; {n_transport} transported basis vectors')
    print(f'PASS: {n_dirs} prime-scale shortest-direction coverage checks; {n_root_pairs} normalized root-pair checks')
    print(f'PASS: {n_proj} exact projection/direct decode identities (small and benchmark factors)')
    print('F45 square-unity roots:',crt_roots(1134903170))
if __name__=='__main__':main()

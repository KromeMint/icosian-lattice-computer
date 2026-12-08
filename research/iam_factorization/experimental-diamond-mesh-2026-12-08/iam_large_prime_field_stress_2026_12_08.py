#!/usr/bin/env python3
"""Exact prime-field curve orders and native transport at large characteristic.
Run adjacent to the previous prime-field, curve-factorization, and area witnesses.
No curve-order computation is claimed above the Hasse-interval test range.
"""
from math import gcd,isqrt,lcm
from random import Random
from time import perf_counter
from collections import Counter
import json
from sympy import isprime,nextprime,factorint
from iam_prime_field_curve_probe_2026_12_08 import GF,clock,diamond_counts,precompute_diamonds,parse
from iam_prime_curve_factorization_2026_12_08 import Curve

def emit(**r):print(json.dumps(r),flush=True)
def eligible(p,kind):return kind is None or ((p%5 in (1,4))==(kind=='split'))
def trial_prime(p):return p>=2 and all(p%d for d in range(2,isqrt(p)+1))
def certify(c):
    p=c['p']
    if 'q' not in c:return trial_prime(p)
    q=c['q']['p'];a=c['witness']
    return certify(c['q']) and q*q>p and (p-1)%q==0 and pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1
def prime_certificate(bits,rng,kind=None):
    if bits<=22:
        while True:
            p=int(nextprime(rng.randrange(1<<(bits-1),(1<<bits)-1)))
            if p.bit_length()==bits and eligible(p,kind) and trial_prime(p):return {'p':p}
    sub=prime_certificate(bits//2+2,rng)
    q=sub['p'];lo=((1<<(bits-1))-1+2*q-1)//(2*q);hi=((1<<bits)-2)//(2*q)
    assert q*q>1<<bits and lo<=hi
    while True:
        p=2*rng.randint(lo,hi)*q+1
        if not eligible(p,kind) or not isprime(p):continue
        for a in range(2,128):
            if pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1:
                c={'p':p,'q':sub,'witness':a};assert certify(c);return c

def sqrt_field(F,n,z=None):
    if n==0:return 0
    q=F.q;f=F
    if f.pow(n,(q-1)//2)!=1:return None
    if q%4==3:return f.pow(n,(q+1)//4)
    h=q-1;s=0
    while h%2==0:h//=2;s+=1
    if z is None:
        for cand in range(F.p if F.root is None else 2,q):
            if f.pow(cand,(q-1)//2)==f.n(1):z=cand;break
        assert z is not None
    x=f.pow(n,(h+1)//2);b=f.pow(n,h);c=f.pow(z,h);m=s
    while b!=1:
        j=1;t=f.m(b,b)
        while t!=1:t=f.m(t,t);j+=1
        assert j<m
        d=f.pow(c,1<<(m-j-1));x=f.m(x,d);c=f.m(d,d);b=f.m(b,c);m=j
    assert f.m(x,x)==n
    return x

def nonsquare(F,rng):
    while True:
        z=rng.randrange(1,F.q)
        if F.pow(z,(F.q-1)//2)==F.n(1):return z

def field_realizations(p,kind):
    if kind=='inert':return [GF(p)]
    f=GF(p,0);z=sqrt_field(f,5)
    a=(1+z)*pow(2,-1,p)%p
    return [GF(p,a),GF(p,(1-a)%p)]

class GeneralCurve(Curve):
    def __init__(self,F,A,B=1):super().__init__(F,A);self.B=B
    def rhs(self,x):
        f=self.F;return f.a(f.a(f.m(f.m(x,x),x),f.m(self.A,x)),self.B)
    def disc(self):
        f=self.F;return f.a(f.k(f.pow(self.A,3),4),f.k(f.m(self.B,self.B),27))
    def neg(self,P):return None if P is None else (P[0],self.F.n(P[1]))

def random_point(E,rng,z):
    F=E.F
    while True:
        x=rng.randrange(F.q);v=sqrt_field(F,E.rhs(x),z)
        if v is not None:return (x,v)

def find_multiple(E,P):
    """Exact interval collision, using only q and a point. Hasse bound
    determines interval; no point count or point order is supplied."""
    q=E.F.q;h=isqrt(4*q);L=q+1-h;U=q+1+h
    w=U-L+1;m=isqrt(w-1)+1
    table={};R=None
    for j in range(m):
        table.setdefault(R,j);R=E.add(R,P)
    jump=E.neg(R);T=E.neg(E.mul(L,P))
    for i in range((w+m-1)//m):
        j=table.get(T)
        if j is not None and L+i*m+j<=U:
            n=L+i*m+j
            assert E.mul(n,P) is None
            return n,len(table),i+1
        T=E.add(T,jump)
    raise AssertionError("no order multiple in Hasse interval")

def exact_point_order(E,P,n):
    fs=factorint(n)
    assert n==__import__('math').prod(k**v for k,v in fs.items()) and all(isprime(k) for k in fs)
    assert E.mul(n,P) is None
    for r in fs:
        while n%r==0 and E.mul(n//r,P) is None:n//=r
    assert E.mul(n,P) is None and all(E.mul(n//r,P) is not None for r in fs if n%r==0)
    return n

def count_curve(E,rng,seed=None):
    F=E.F;h=isqrt(4*F.q);L=F.q+1-h;U=F.q+1+h
    z=nonsquare(F,rng);exponent=1;cert=[];babies=giants=0
    for i in range(12):
        P=seed if i==0 and seed is not None else random_point(E,rng,z)
        n,b,g=find_multiple(E,P);babies+=b;giants+=g
        r=exact_point_order(E,P,n);exponent=lcm(exponent,r)
        cert.append({'point':P,'order':r,'factorization':{str(k):v for k,v in factorint(r).items()}})
        q0=(L+exponent-1)//exponent;q1=U//exponent
        assert q0<=q1
        if q0==q1:
            count=q0*exponent
            assert all(E.mul(count,tuple(c['point'])) is None for c in cert)
            # independent point checks, not needed for uniqueness proof
            for _ in range(3):assert E.mul(count,random_point(E,rng,z)) is None
            return count,cert,babies,giants
    raise AssertionError("group order unresolved by point-order lcm")

def jacobian_mul(E,k,P):
    """Independent inversion-free scalar chain, affine normalization at end."""
    f=E.F
    def sq(x):return f.m(x,x)
    def double(R):
        X,Y,Z=R
        if Z==0 or Y==0:return (0,1,0)
        XX,YY,ZZ=sq(X),sq(Y),sq(Z);YYYY=sq(YY)
        S=f.k(f.m(X,YY),4);M=f.a(f.k(XX,3),f.m(E.A,sq(ZZ)))
        T=f.s(sq(M),f.k(S,2))
        return T,f.s(f.m(M,f.s(S,T)),f.k(YYYY,8)),f.k(f.m(Y,Z),2)
    def mixed(R,Q):
        X,Y,Z=R
        if Q is None:return R
        x,y=Q
        if Z==0:return (x,y,1)
        ZZ=sq(Z);H=f.s(f.m(x,ZZ),X);D=f.s(f.m(y,f.m(ZZ,Z)),Y)
        if H==0:return double(R) if D==0 else (0,1,0)
        HH=sq(H);HHH=f.m(H,HH);V=f.m(X,HH)
        T=f.s(f.s(sq(D),HHH),f.k(V,2))
        return T,f.s(f.m(D,f.s(V,T)),f.m(Y,HHH)),f.m(Z,H)
    R=(0,1,0)
    for bit in bin(k)[2:]:
        R=double(R)
        if bit=='1':R=mixed(R,P)
    X,Y,Z=R
    if Z==0:return None
    zi=f.inv(Z);zz=sq(zi)
    Q=(f.m(X,zz),f.m(Y,f.m(zz,zi)));assert E.on(Q);return Q

def transport(E,P,Q,n):
    U,V=P,Q;a,b=0,1
    for _ in range(n):
        U,V=V,E.add(U,V);a,b=b,a+b
    assert U==E.add(jacobian_mul(E,b-a,P),jacobian_mul(E,a,Q))
    assert V==E.add(jacobian_mul(E,a,P),jacobian_mul(E,b,Q))
    for _ in range(n):U,V=E.add(V,E.neg(U)),U
    assert U==P and V==Q

def golden_pair_check(p,kind,rng):
    # Full split or inert algebra; no arbitrary inverse of a zero divisor.
    F=GF(p);M=p-1 if kind=='split' else p+1;g=F.m(F.phi,F.phi)
    assert F.norm(g)==1 and F.pow(g,M)==1
    for _ in range(16):
        t=rng.randrange(p*p);u=rng.randrange(p*p);k=rng.randrange(M)
        assert F.norm(F.m(t,u))==F.norm(t)*F.norm(u)%p
        assert F.conj(F.m(t,u))==F.m(F.conj(t),F.conj(u))
        if kind=='inert':assert F.pow(t,p)==F.conj(t)
        v=F.pow(g,k);w=F.m(v,g)
        by,ax=divmod(v,p);dy,cx=divmod(w,p)
        assert (ax*dy-by*cx)%p==g//p
    return M

def order_batch(rng,bits_list=(24,36,48,56)):
    for bits in bits_list:
        for kind in ('split','inert'):
            pbits=bits if kind=='split' else bits//2
            cert=prime_certificate(pbits,rng,kind);p=cert['p'];assert certify(cert)
            emit(event='prime_certificate',purpose='count',kind=kind,bits=pbits,certificate=cert)
            orders=[]
            for F in field_realizations(p,kind):
                t=perf_counter();E=GeneralCurve(F,F.phi);P=(0,1)
                assert E.disc()!=0 and E.on(P)
                N,C,b,g=count_curve(E,rng,P)
                seed=exact_point_order(E,P,N)
                d=nonsquare(F,rng);T=GeneralCurve(F,F.m(E.A,F.m(d,d)),F.pow(d,3))
                Nt,Ct,bt,gt=count_curve(T,rng)
                assert N+Nt==2*(F.q+1)
                if F.root is None:
                    shadow=GeneralCurve(F,F.conj(E.A))
                    for row in C:
                        R=tuple(F.conj(v) for v in row['point'])
                        assert shadow.on(R) and shadow.mul(row['order'],R) is None
                        assert exact_point_order(shadow,R,row['order'])==row['order']
                orders.append(seed)
                emit(event='curve_order',p=p,kind=kind,root=F.root,q=F.q,N=N,seed_order=seed,
                     order_factors={str(k):v for k,v in factorint(N).items()},twist_N=Nt,
                     curve_certificate=C,twist_certificate=Ct,twist_non_square=d,
                     baby_steps=b+bt,giant_steps=g+gt,seconds=perf_counter()-t)
            if len(orders)==2:
                period=lcm(30,*orders);emit(event='dual_period',p=p,seed_orders=orders,
                                           overlap=gcd(*orders),joint_h30_period=period)

def stress_batch(rng):
    V,perm=parse();diamonds=precompute_diamonds(V)
    for bits in (64,128,256,512,1024):
        for kind in ('split','inert'):
            t=perf_counter();cert=prime_certificate(bits,rng,kind);assert certify(cert);p=cert['p']
            emit(event='prime_certificate',purpose='stress',kind=kind,bits=bits,certificate=cert)
            M=golden_pair_check(p,kind,rng)
            for F in field_realizations(p,kind):
                E=GeneralCurve(F,F.phi);P=(0,1);assert E.disc()!=0
                assert clock(F,V,perm)==120 and diamond_counts(F,diamonds)==(480,0,1920)
                d=nonsquare(F,rng);Q=random_point(E,rng,d)
                for _ in range(4):
                    k=rng.getrandbits(bits*2);j=rng.getrandbits(bits)
                    R=E.mul(k,P);S=E.mul(j,Q)
                    assert R==jacobian_mul(E,k,P) and S==jacobian_mul(E,j,Q)
                    assert E.on(R) and E.on(S) and E.on(E.add(R,S))
                    assert E.add(E.add(R,S),E.neg(S))==R
                    if kind=='inert':
                        C=GeneralCurve(F,F.conj(E.A));Rc=None if R is None else tuple(F.conj(z) for z in R)
                        assert C.mul(k,P)==Rc
                # Two independent curve seeds are carried, not synchronized copies.
                transport(E,P,Q,2*bits)
                emit(event='stress',p=p,p_bits=bits,kind=kind,root=F.root,field_bits=F.q.bit_length(),
                     native_nodes=120,nonzero_diamonds=1920,zero_diamonds=480,
                     affine_projective_scalar_checks=8,fibonacci_ticks=2*bits,norm_conic_return=M,
                     seconds=perf_counter()-t,curve_order='not computed')
if __name__=='__main__':
    import sys
    rng=Random(6812082026)
    if len(sys.argv)==1 or sys.argv[1]=='count':order_batch(rng,tuple(map(int,sys.argv[2:])) or (24,36,48,56))
    if len(sys.argv)==1 or sys.argv[1]=='stress':stress_batch(rng)
    emit(event='PASS')

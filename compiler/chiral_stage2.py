#!/usr/bin/env python3
"""Chiral finder — stage 2: datapath identities, cost/latency, D routing, hardness (standalone, fast)."""
import random, math
def jacobi(a,n):
    a%=n; r=1
    while a:
        while a%2==0:
            a//=2
            if n%8 in (3,5): r=-r
        a,n=n,a
        if a%4==3 and n%4==3: r=-r
        a%=n
    return r if n==1 else 0
def is_square(n):
    r=math.isqrt(n); return r*r==n
def selfridge_D(n):
    if is_square(n): return None          # no inert eigendirection -> n is a perfect square (composite)
    D=5
    while jacobi(D,n)!=-1: D=-D-2 if D>0 else -D+2
    return D
def ring_mul(u,v,D,n):
    (a,b),(c,d)=u,v
    ac=(a*c)%n; bd=(b*d)%n; adbc=((a+b)*(c+d)-ac-bd)%n     # Karatsuba: 3 F_n-mults
    return ((ac+D*bd)%n, adbc%n)
def powr(base,m,D,n):
    R=(1%n,0)
    for bit in bin(m)[2:]:
        R=ring_mul(R,R,D,n)
        if bit=='1': R=ring_mul(R,base,D,n)
    return R
def left_strong_fermat2(n,c):
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    x=1;b=2%n
    for bit in bin(d)[2:]:
        x=(x*x)%n;c[0]+=1
        if bit=='1':x=(x*b)%n;c[0]+=1
    if x==1 or x==n-1:return True
    for _ in range(s-1):
        x=(x*x)%n;c[0]+=1
        if x==n-1:return True
    return False
def right_strong_lucas(n,c):
    D=selfridge_D(n)
    if D is None: return False,None
    P=1;inv2=pow(2,n-2,n)
    alpha=((P*inv2)%n,inv2%n);d=n+1;s=0
    while d%2==0:d//=2;s+=1
    R=(1%n,0);base=alpha
    for bit in bin(d)[2:]:
        R=ring_mul(R,R,D,n);c[0]+=3
        if bit=='1':R=ring_mul(R,base,D,n);c[0]+=3
    if R[1]%n==0:return True,D
    Rk=R
    for _ in range(s):
        if (2*Rk[0])%n==0:return True,D
        Rk=ring_mul(Rk,Rk,D,n);c[0]+=3
    return False,D
def chiral_bpsw(n):
    if n<2:return False
    for p in(2,3,5):
        if n==p:return True
        if n%p==0:return False
    if is_square(n):return False
    if not left_strong_fermat2(n,[0]):return False
    return right_strong_lucas(n,[0])[0]

print("="*80); print("CHIRAL FINDER STAGE 2 — datapath, cost/latency, routing, hardness"); print("="*80)
# (A) conjugate == free Frobenius fold; V from one chain
ok_conj=ok_uv=trials=0
for _ in range(3000):
    n=random.randrange(10**6,10**8)|1
    if is_square(n): continue
    D=selfridge_D(n);inv2=pow(2,n-2,n)
    alpha=(inv2%n,inv2%n);conj=(inv2%n,(-inv2)%n)
    m=random.randrange(2,n)
    am=powr(alpha,m,D,n);amc=powr(conj,m,D,n)
    fold=(am[0],(-am[1])%n)
    trials+=1
    if fold==amc:ok_conj+=1
    if (am[0]+amc[0])%n==(2*am[0])%n:ok_uv+=1
print(f"\n(A) conjugate == FREE Frobenius fold (t->-t): {ok_conj}/{trials}   V_m==2*Re from one chain: {ok_uv}/{trials}")

# (B) cost & latency
survs=[n for n in range(7,300000) if n%2 and n%3 and n%5]
random.shuffle(survs);sample=survs[:8000]
L=R=coupled=0
for n in sample:
    cl=[0];cr=[0];left_strong_fermat2(n,cl);right_strong_lucas(n,cr)
    L+=cl[0];R+=cr[0];coupled+=3*n.bit_length()
nL=L/len(sample);nR=R/len(sample);serial_old=coupled/len(sample)+nL;lat=max(nL,nR)
print(f"\n(B) per-candidate (avg over {len(sample)}):")
print(f"    LEFT  base-2 Fermat : {nL:6.1f} modmuls")
print(f"    RIGHT strong Lucas  : {nR:6.1f} F_n-mults (one alpha-chain, conjugate free)")
print(f"    OLD serial (coupled U,V ladder + Fermat): {serial_old:6.1f}")
print(f"    NEW chiral latency = max(L,R)           : {lat:6.1f}   -> {serial_old/lat:.2f}x faster/candidate")

# (C) routing
from collections import Counter
Dc=Counter(d for d in map(selfridge_D,sample) if d is not None);tot=sum(Dc.values())
print(f"\n(C) discriminant routing: D=5 GOLDEN sqrt5 on {100*Dc[5]/tot:.1f}% (n==+-2 mod5, inert); top: {dict(Dc.most_common(5))}")

# (D) hardness
spsp2=[2047,3277,4033,4681,8321,15841,29341,42799,49141,52633,65281,74665,80581,85489,88357,104653,130561,196093,220729,233017,252601,253241,256999,271951,280601,314821,357761,390937,458989,476971,486737]
carm=[561,1105,1729,2465,2821,6601,8911,10585,15841,29341,41041,46657,52633,62745,63973,75361,101101,115921,126217,162401,172081,188461,252601,278545,294409,314821,334153,340561,399001,410041,449065,488881,512461]
bad=[m for m in spsp2 if chiral_bpsw(m)];badc=[m for m in carm if chiral_bpsw(m)]
print(f"\n(D) base-2 strong pseudoprimes ({len(spsp2)}) passing: {bad if bad else 'NONE (Lucas half catches all)'}")
print(f"    Carmichael numbers ({len(carm)}) passing: {badc if badc else 'NONE'}")
print("="*80)

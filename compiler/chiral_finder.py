#!/usr/bin/env python3
"""CHIRAL prime finder (sim + validation).

The finder is BPSW-grade (proven 0 counterexample < 2^64) but restructured onto the carrier's own
eigenstructure so the two halves run as independent LEFT || RIGHT engines:

  LEFT  engine: strong base-2 Fermat   -- scalar chain 2^d mod n
  RIGHT engine: strong Lucas (Selfridge D) -- ONE chain alpha^m in R=Z/n[t]/(t^2 - D),
                where alpha=(1+t)/2 is a fold-eigendirection; its conjugate alpha^bar = FROBENIUS FOLD
                (t -> -t) is FREE, so V_m=2*Re(alpha^m), U_m*sqrt D = 2*Im(alpha^m) come from the SINGLE chain.

BPSW's Selfridge rule always picks D with (D|n) = -1  => sqrt D is NOT in F_n => alpha lives in F_{n^2}
and its conjugate is the free Frobenius fold. For n = +-2 mod 5 that D is 5 -- the GOLDEN discriminant
(the carrier's own sqrt5); for n = +-1 mod 5 it is the next small D (-7,13,...). Same datapath, D is a constant.

LEFT and RIGHT share only n -> they run in parallel; both verdicts are required (AND). Per-candidate latency
is max(left,right), not the sum. This module: (1) validates 0 FN/FP exact vs a sieve, (2) proves the datapath
identities (conjugate free; U,V from one chain), (3) counts modmuls/latency vs the coupled serial ladder."""
import time
def eratos(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s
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

# ---------- LEFT engine: strong base-2 Fermat (scalar chain) ----------
def left_strong_fermat2(n, counter):
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    # x = 2^d mod n by square-and-multiply (count modmuls)
    x=1; b=2%n
    for bit in bin(d)[2:]:
        x=(x*x)%n; counter[0]+=1
        if bit=='1': x=(x*b)%n; counter[0]+=1
    if x==1 or x==n-1: return True
    for _ in range(s-1):
        x=(x*x)%n; counter[0]+=1
        if x==n-1: return True
    return False

# ---------- RIGHT engine: strong Lucas via ONE alpha-chain in F_{n^2}, conjugate FREE ----------
def selfridge_D(n):
    D=5
    while jacobi(D,n)!=-1:
        D = -D-2 if D>0 else -D+2
    return D
def ring_mul(u,v,D,n):          # (A+Bt)(C+Dt) in Z/n[t]/(t^2 - D) ; returns (re,im), counts F_n-mults
    (a,b),(c,d)=u,v
    ac=(a*c)%n; bd=(b*d)%n; adbc=((a+b)*(c+d)-ac-bd)%n     # Karatsuba: 3 F_n-mults
    return ((ac + D*bd)%n, adbc%n)
def right_strong_lucas(n, counter):
    D=selfridge_D(n); P=1; Q=(1-D)//4
    inv2=pow(2, n-2, n)
    alpha=((P*inv2)%n, inv2%n)                 # (P + t)/2  -- the eigen-direction; t = sqrt D
    d=n+1; s=0
    while d%2==0: d//=2; s+=1
    # alpha^d by square-and-multiply in the ring (this is the RIGHT chain; conjugate is free)
    def rmul(u,v): 
        counter[0]+=3
        return ring_mul(u,v,D,n)
    R=(1%n,0); base=alpha
    for bit in bin(d)[2:]:
        R=rmul(R,R)
        if bit=='1': R=rmul(R,base)
    # from ONE chain: V_d = 2*Re, U_d*sqrtD = 2*Im  -> U_d = 2*Im * (sqrtD)^{-1}; but strong test uses U_d==0 / V==0
    def U_of(R):  # U proportional to Im(R); U==0 iff Im==0
        return R[1]%n
    def V_of(R):
        return (2*R[0])%n
    # conjugate (Frobenius fold): (Re, -Im) -- FREE, no mults. verify identity separately in main.
    if U_of(R)==0: return True, D
    Rk=R
    for _ in range(s):
        if V_of(Rk)==0: return True, D
        Rk=rmul(Rk,Rk)
    return False, D

def chiral_bpsw(n, cl, cr):
    if n<2: return False
    for p in (2,3,5):
        if n==p: return True
        if n%p==0: return False
    a=left_strong_fermat2(n, cl)
    if not a: return False                      # short-circuit like real BPSW
    b,_=right_strong_lucas(n, cr)
    return b

# =================== VALIDATION ===================
print("="*80); print("CHIRAL FINDER — validation (base-2 Fermat LEFT || strong Lucas RIGHT, eigenbasis)"); print("="*80)
NMAX=10**6
prime=eratos(NMAX)
t0=time.time(); fn=fp=0; conf=0; cl=[0]; cr=[0]
Dhist={}
for n in range(7,NMAX):
    if n%2==0 or n%3==0 or n%5==0:   # wheel-30 (native, free)
        got=False
    else:
        # for cost stats also record D
        got=chiral_bpsw(n,cl,cr)
    if got: conf+=1
    if prime[n] and not got: fn+=1
    if got and not prime[n]: fp+=1
dt=time.time()-t0
print(f"\n[7,{NMAX}): confirmed={conf}  true pi(range)={sum(prime[7:])}  FN={fn} FP={fp}  ({dt:.1f}s)"
      f"  -> {'EXACT 0/0' if fn==0 and fp==0 else 'ERROR'}")

# =================== STAGE 2: datapath identities, cost/latency, D routing, hardness ===================
import random
print("\n"+"="*80); print("STAGE 2 — datapath fidelity, cost/latency, routing, hardness"); print("="*80)

# (A) conjugate is the FREE Frobenius fold: alpha^m in F_{n^2}, conj = (Re,-Im); check == direct conjugate powering
def powr(base,m,D,n):
    R=(1%n,0)
    for bit in bin(m)[2:]:
        R=ring_mul(R,R,D,n)
        if bit=='1': R=ring_mul(R,base,D,n)
    return R
ok_conj=ok_uv=0; trials=0
for _ in range(2000):
    n=random.randrange(10**6,10**7)|1
    D=selfridge_D(n); inv2=pow(2,n-2,n)
    alpha=((inv2)%n, inv2%n); conj=((inv2)%n, (-inv2)%n)   # (1+t)/2 and (1-t)/2
    m=random.randrange(2,n)
    am=powr(alpha,m,D,n)
    am_conj_direct=powr(conj,m,D,n)
    am_conj_fold=(am[0],(-am[1])%n)          # FREE: flip t-sign, zero mults
    trials+=1
    if am_conj_fold==am_conj_direct: ok_conj+=1
    # V_m = alpha^m + conj^m = 2*Re ; (alpha^m - conj^m) = 2*Im*t  -> both from the single chain am
    V=(am[0]+am_conj_direct[0])%n; twoRe=(2*am[0])%n
    if V==twoRe: ok_uv+=1
print(f"(A) conjugate == free Frobenius fold (t->-t): {ok_conj}/{trials}   V_m==2*Re from one chain: {ok_uv}/{trials}")
print(f"    -> RIGHT engine runs ONE alpha-chain; the conjugate (and thus U,V) cost ZERO extra mults.")

# (B) cost & latency: left (Fermat) modmuls, right (Lucas) F_n-mults, per candidate over survivors to 1e6
survs=[n for n in range(7,10**6) if n%2 and n%3 and n%5]
random.shuffle(survs); sample=survs[:20000]
L=R=0; Lmax=Rmax=0; coupled=0
for n in sample:
    cl=[0]; cr=[0]
    left_strong_fermat2(n,cl)
    right_strong_lucas(n,cr)
    L+=cl[0]; R+=cr[0]
    coupled += 3*(n.bit_length())   # old coupled U,V ladder ~3 F_n-mults/bit, serial with Fermat
nL=L/len(sample); nR=R/len(sample)
serial_old = coupled/len(sample) + nL          # old: coupled Lucas ladder THEN base-2, serial
chiral_latency = max(nL, nR)                    # new: left || right, both required
print(f"\n(B) per-candidate (avg over {len(sample)} survivors to 1e6):")
print(f"    LEFT  base-2 Fermat : {nL:6.1f} modmuls")
print(f"    RIGHT strong Lucas  : {nR:6.1f} F_n-mults (one alpha-chain, conjugate free)")
print(f"    OLD serial (coupled Lucas ladder + Fermat): {serial_old:6.1f}")
print(f"    NEW chiral latency  = max(L,R)             : {chiral_latency:6.1f}   -> {serial_old/chiral_latency:.2f}x faster/candidate")

# (C) Selfridge D routing: how often is the discriminant the GOLDEN sqrt5?
from collections import Counter
Dc=Counter(selfridge_D(n) for n in sample)
golden=Dc[5]; tot=sum(Dc.values())
print(f"\n(C) discriminant routing: D=5 (GOLDEN sqrt5) on {100*golden/tot:.1f}% of candidates "
      f"(= n==+-2 mod5, inert); others: {dict(Dc.most_common(5))}")

# (D) hardness: known base-2 strong pseudoprimes and Carmichael numbers must NOT pass (need the Lucas half)
spsp2=[2047,3277,4033,4681,8321,15841,29341,42799,49141,52633,65281,74665,80581,85489,88357]  # strong psp base 2
carm=[561,1105,1729,2465,2821,6601,8911,10585,15841,29341,41041,46657,52633,62745,63973,75361]
def full(n): cl=[0];cr=[0]; return chiral_bpsw(n,cl,cr)
bad=[m for m in spsp2 if full(m)]
badc=[m for m in carm if full(m)]
print(f"\n(D) base-2 strong pseudoprimes passing chiral BPSW: {bad if bad else 'NONE (Lucas half catches all)'}")
print(f"    Carmichael numbers passing: {badc if badc else 'NONE'}")
print("="*80)

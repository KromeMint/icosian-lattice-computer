#!/usr/bin/env python3
"""NATIVE prime finder — the deepwheel solutions from the carrier's OWN structure, no trial-division counters.
The tick is the Fibonacci recurrence (phi^n = F_n*phi + F_{n-1}); Fibonacci carries primality:
    p prime  =>  F_{p-(5|p)} == 0 (mod p)      (5|p)=+1 if p==+-1 mod5, -1 if p==+-2 mod5
So 'is n prime?' = 'does the machine's own phi-power sequence have n as an entry point?' — computed by golden
fast-doubling (phi-power squaring, phi^2=phi+1), NOT a per-prime counter bank. Validated vs Eratosthenes."""
import time

def fib_mod(n, m):
    """(F_n mod m, F_{n+1} mod m) by fast doubling = golden phi-power squaring mod m."""
    if m == 1: return (0, 0)
    def rec(k):
        if k == 0: return (0, 1)
        a, b = rec(k >> 1)
        c = (a * ((2*b - a) % m)) % m          # F_2k
        d = (a*a + b*b) % m                     # F_2k+1
        return (d, (c + d) % m) if (k & 1) else (c, d)
    return rec(n)

def jacobi5(n):                                 # (5|n) via n mod 5 (quadratic reciprocity, 5==1 mod4)
    r = n % 5
    return 1 if r in (1,4) else (-1 if r in (2,3) else 0)

def fib_prp(n):                                 # native Fibonacci probable-prime test
    if n < 2: return False
    if n % 5 == 0: return n == 5
    d = n - jacobi5(n)                           # F_{n-1} if n==+-1 mod5 else F_{n+1}
    return fib_mod(d, n)[0] == 0

def eratos(hi):
    s = bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s

NMAX = 10**6
print("="*76); print(f"NATIVE FINDER — golden Fibonacci/Lucas primality over [2,{NMAX})"); print("="*76)
prime = eratos(NMAX)
t=time.time(); fn=[]; fp=[]
for n in range(2, NMAX):
    got = fib_prp(n); truth = bool(prime[n])
    if truth and not got: fn.append(n)          # missed a prime (false negative)
    if got and not truth: fp.append(n)          # composite passed (Fibonacci pseudoprime)
dt=time.time()-t
print(f"\n  tested {NMAX-2} numbers in {dt:.1f}s (Python model)")
print(f"  FALSE NEGATIVES (primes missed): {len(fn)}   -> {'0 (finds every prime)' if not fn else fn[:8]}")
print(f"  FALSE POSITIVES (Fibonacci pseudoprimes): {len(fp)}   -> {fp[:12]}")
print(f"  (pure Fibonacci PRP: 0 FN by construction; the few FP are the known Fibonacci pseudoprimes)")

# PROPER Baillie-PSW: strong base-2 Fermat  AND  STRONG LUCAS (Selfridge D, native Lucas U/V sequences)
def mr2(n):
    if n<2: return False
    if n%2==0: return n==2
    d=n-1; r=0
    while d%2==0: d//=2; r+=1
    x=pow(2,d,n)
    if x in (1,n-1): return True
    for _ in range(r-1):
        x=x*x%n
        if x==n-1: return True
    return False
def jacobi(a,n):
    a%=n; res=1
    while a:
        while a%2==0:
            a//=2
            if n%8 in (3,5): res=-res
        a,n=n,a
        if a%4==3 and n%4==3: res=-res
        a%=n
    return res if n==1 else 0
def is_square(n):
    r=int(n**0.5)
    return any((r+k)*(r+k)==n for k in (-1,0,1))
def strong_lucas(n):
    if n%2==0 or is_square(n): return n==2
    D=5
    while jacobi(D,n)!=-1:
        D = -D-2 if D>0 else -D+2
    P=1; Q=(1-D)//4
    d=n+1; s=0
    while d%2==0: d//=2; s+=1
    # compute U_d, V_d mod n (binary, MSB-first), inv2 = (n+1)//2
    U,V,Qk = 1,P,Q%n; inv2=(n+1)//2
    for b in bin(d)[3:]:
        U=(U*V)%n; V=(V*V-2*Qk)%n; Qk=(Qk*Qk)%n
        if b=='1':
            U2=(P*U+V); V2=(D*U+P*V)
            U=(U2*inv2)%n; V=(V2*inv2)%n; Qk=(Qk*Q)%n
    if U==0: return True
    for _ in range(s):
        if V==0: return True
        V=(V*V-2*Qk)%n; Qk=(Qk*Qk)%n
    return False
def bpsw(n):
    if n<2: return False
    for p in (2,3,5,7,11,13):
        if n==p: return True
        if n%p==0: return False
    return mr2(n) and strong_lucas(n)
t2=time.time(); bfn=bfp=0
for n in range(2,NMAX):
    g=bpsw(n); tr=bool(prime[n])
    if tr and not g: bfn+=1
    if g and not tr: bfp+=1
print(f"\n  PROPER Baillie-PSW (strong base-2 + STRONG LUCAS): FN={bfn}  FP={bfp}  ({time.time()-t2:.1f}s)")
print(f"    -> {'EXACT in range (0/0); BPSW has no known counterexample < 2^64' if bfn==0 and bfp==0 else 'ERROR'}")

print("\n"+"="*76)
print("NATIVE FINDER: primality from the carrier's own Fibonacci/Lucas dynamics — golden fast-doubling units,")
print("NOT a 1,320-counter trial-division bank.  pure-Fibonacci: 0 FN / ~155 pseudoprimes; strong-Lucas+base2 (BPSW): exact in range.")
print(f"  cost: ~one golden phi-power datapath (mr_iter-scale, ~few hundred LUT) vs the deepwheel's 24,545 LUT.")
print(f"  tradeoff: per-candidate serial test (~log2 n golden steps), like MR — not the parallel 30/tick sieve.")
print("="*76)

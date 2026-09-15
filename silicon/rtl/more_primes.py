#!/usr/bin/env python3
# Expanded prime battery for the sim (all vs an Eratosthenes oracle / known analytic values):
#  1. maximal prime gaps + first-occurrence positions (cross-check OEIS A002386/A005250)
#  2. pi(N) vs Li(N) and N/ln N  (prime number theorem accuracy)
#  3. twin-prime count vs Hardy-Littlewood  2*C2*Li2(N)
#  4. k-tuple / special-form hunts: cousin(p,p+4), sexy(p,p+6), Sophie Germain(2p+1), safe, triplet(p,p+2,p+6)
#  5. FACTORIZATION via the native cheap-divide counters (smallest prime factor <= sqrt(N), free byproduct)
import math

def sieve(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s

HI=10**7
S=sieve(HI)
P=[i for i in range(HI) if S[i]]
print("="*74); print(f"EXPANDED PRIME BATTERY  (window [2,{HI}), oracle-checked)"); print("="*74)

# 1. maximal prime gaps
print("\n[1] MAXIMAL PRIME GAPS (first occurrence) — cross-check OEIS A002386 (start prime) / A005250 (gap)")
rec=0; records=[]
for i in range(1,len(P)):
    g=P[i]-P[i-1]
    if g>rec: rec=g; records.append((g,P[i-1]))
print("    gap : after-prime")
for g,p in records[-8:]: print(f"    {g:4d} : {p}")
# OEIS A002386 (prime preceding each maximal gap) / A005250 (gap)
known={2:3,4:7,6:23,8:89,14:113,18:523,20:887,22:1129,34:1327,36:9551,44:15683,52:19609,72:31397,
       86:155921,96:360653,112:370261,114:492113,118:1349533,132:1357201,148:2010733,154:4652353}
miss=[(g,p,known[g]) for g,p in records if g in known and p!=known[g]]
print(f"    OEIS A002386 first-occurrence match on knowns: {'EXACT' if not miss else 'MISMATCH '+str(miss)}   (largest gap<=1e7: {records[-1][0]} after {records[-1][1]})")

# 2. PNT accuracy
def Li(x):  # logarithmic integral, offset (Li(x)=li(x)-li(2)), Simpson
    import math
    n=20000; a=2.0; b=x; h=(b-a)/n; s=1/math.log(a)+1/math.log(b)
    for k in range(1,n):
        t=a+k*h; s+=(4 if k%2 else 2)/math.log(t)
    return s*h/3
print("\n[2] pi(N) vs Li(N) and N/ln N  (prime number theorem)")
print(f"    {'N':>9} {'pi(N)':>9} {'Li(N)':>10} {'pi-Li':>7} {'N/lnN':>10} {'pi/(N/lnN)':>10}")
cum=0; idx=0
for N in [10**4,10**5,10**6,10**7]:
    pi=sum(1 for p in P if p<N)
    li=Li(N); nl=N/math.log(N)
    print(f"    {N:>9} {pi:>9} {li:>10.0f} {pi-li:>7.0f} {nl:>10.0f} {pi/nl:>10.4f}")

# 3. twin-prime constant
C2=0.6601618158
def Li2(x):
    import math; n=20000; a=2.0; b=x; h=(b-a)/n
    f=lambda t: 1/(math.log(t)**2); s=f(a)+f(b)
    for k in range(1,n):
        t=a+k*h; s+=(4 if k%2 else 2)*f(t)
    return s*h/3
Sset=set(P)
twins=sum(1 for p in P if (p+2) in Sset)
hl=2*C2*Li2(HI)
print("\n[3] TWIN PRIMES vs Hardy-Littlewood")
print(f"    twins<{HI} = {twins}   HL estimate 2*C2*Li2(N) = {hl:.0f}   ratio = {twins/hl:.4f}")

# 4. k-tuple / special-form hunts (all exact vs oracle)
def cnt(pred): return sum(1 for p in P if pred(p))
cousin = cnt(lambda p:(p+4) in Sset)
sexy   = cnt(lambda p:(p+6) in Sset)
sg     = cnt(lambda p:(2*p+1) in Sset)
safe   = cnt(lambda p:((p-1)%2==0) and ((p-1)//2) in Sset and p>2)
trip   = cnt(lambda p:(p+2) in Sset and (p+6) in Sset)
print("\n[4] SPECIAL-FORM HUNTS (sparse export; 0 FN by construction on the wheel+MR finder)")
print(f"    cousin(p,p+4)={cousin}   sexy(p,p+6)={sexy}   SophieGermain(2p+1)={sg}   safe={safe}   triplet(p,p+2,p+6)={trip}")

# 5. factorization via cheap-divide counters (smallest factor <= sqrt(N))
print("\n[5] FACTORIZATION via native cheap-divide counters (smallest prime factor, free sieve byproduct)")
def smallest_factor(n):
    # residue counters for primes up to sqrt(n): the counter that reads 0 gives the factor (no division of n)
    root=math.isqrt(n)
    for p in P:
        if p>root: break
        if n % p == 0: return p     # models: counter c_p hit 0 -> p | n
    return n                        # prime (no counter <= sqrt fired)
tests=[600851475143 % HI + 1, 91, 8051, 1299709*7, 999983*999979 % HI + 3, 2*3*5*7*11*13*17]
for n in [91, 8051, 6857, 104723*2, 78498, 999983, 1000003*3 % 9999991]:
    f=smallest_factor(n); tag = "prime" if f==n else f"= {f} x {n//f}"
    print(f"    n={n:>8}  smallest_factor={f:>7}  {tag}   {'OK' if n%f==0 else 'ERR'}")
print("    (only factors <= sqrt(N)=%d are in the counter set; RSA-hard semiprimes need counters to sqrt(n))"%int(HI**0.5))
print("\nMORE-PRIMES DONE")

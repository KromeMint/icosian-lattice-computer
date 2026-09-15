#!/usr/bin/env python3
"""Rethink: DROP the deep-sieve counter banks. Native prime stack = wheel-30 (native, free) -> native Lucas
(phi fast-doubling, BPSW) confirmation. No mod-7..sqrt(N) odometers anywhere. Verify exact, quantify vs the
deep sieve, and show it is FIXED-AREA for any n (the deep sieve grows as pi(sqrt N) and leaves the chip)."""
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
def strong_lucas(n):
    if n%2==0: return n==2
    r=int(n**.5)
    if r*r==n: return False
    D=5
    while jacobi(D,n)!=-1: D=-D-2 if D>0 else -D+2
    P=1;Q=(1-D)//4; d=n+1;s=0
    while d%2==0: d//=2;s+=1
    U,V,Qk=1,P,Q%n; inv2=(n+1)//2
    for b in bin(d)[3:]:
        U=U*V%n; V=(V*V-2*Qk)%n; Qk=Qk*Qk%n
        if b=='1': U,V=((U+V)*inv2)%n,((D*U+V)*inv2)%n; Qk=Qk*Q%n
    if U==0: return True
    for _ in range(s):
        if V==0: return True
        V=(V*V-2*Qk)%n; Qk=Qk*Qk%n
    return False
def mr2(n):
    d=n-1;r=0
    while d%2==0:d//=2;r+=1
    x=pow(2,d,n)
    if x in (1,n-1):return True
    for _ in range(r-1):
        x=x*x%n
        if x==n-1:return True
    return False

NMAX=10**6
prime=eratos(NMAX)
print("="*74); print("NATIVE PRIME STACK — wheel-30 (native) + native Lucas (BPSW), NO deep counters"); print("="*74)
# wheel-30 native pre-filter, then native Lucas confirmation
t=time.time(); fn=fp=0; confirmed=0
for n in range(2,NMAX):
    if n>5 and (n%2==0 or n%3==0 or n%5==0):   # wheel-30 strike (native/free)
        got=False
    elif n<7:
        got=(n in (2,3,5))
    else:
        got = mr2(n) and strong_lucas(n)         # native Lucas + base-2 (BPSW)
    if got: confirmed+=1
    if prime[n] and not got: fn+=1
    if got and not prime[n]: fp+=1
print(f"\n  [2,{NMAX}): confirmed={confirmed}  true pi={sum(prime)}  FN={fn} FP={fp}  ({time.time()-t:.1f}s)  -> {'EXACT (0/0)' if fn==0 and fp==0 else 'ERR'}")

print("\n  ARCHITECTURE: wheel-30 recurrence (~660 LUT, native, free) + K native Lucas cores (922 LUT each, MEASURED)")
print("  NO mod-7..sqrt(N) counter bank.  Both stages are FIXED SIZE for ANY n <= 2^32.\n")
print(f"  {'N':>10} | {'deep-sieve LUT (counter bank)':>30} | {'native stack LUT (wheel + K Lucas)':>34}")
import math
def pi_sqrt(N):
    r=math.isqrt(N); s=eratos(r+1); return sum(s)-3   # counters = primes 7..sqrt(N)
for N,K in [(10**6,26),(10**7,26),(10**8,26),(10**12,26)]:
    deep = pi_sqrt(N)*8*18 if N<=10**8 else pi_sqrt(N)*8*18   # ~8 spokes x ~18 LUT/counter
    deep_txt = f"{deep:,} ({'FITS' if deep<117120 else '> CHIP'})"
    native = 660 + K*922
    print(f"  {N:>10} | {deep_txt:>30} | {native:,} ({K} cores, {'FITS' if native<117120 else '>chip'})")
print("\n  -> the deep sieve GROWS with N and leaves the chip by ~10^8; the native stack is CONSTANT")
print("     (~24.6k LUT for 26 Lucas cores) and works to 2^32 with the SAME fabric. Drop the deep layers.")
print("="*74)

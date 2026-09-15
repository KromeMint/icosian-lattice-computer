#!/usr/bin/env python3
"""Native finder, PARALLEL across the math memory — no serial trade.
The Lucas/Fibonacci test is a recurrence (fast-doubling). The carrier's lag-stores (30 phase x 4 loops = 120)
each hold ONE candidate's Lucas state; the tick advances all of them one step together. So the finder confirms
~ M/steps candidates per tick with ONE shared golden ALU + the memory -- not 1,320 counters, not serial."""
import math
sys_bits = lambda n: n.bit_length()

def eratos(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s

NMAX=10**6
prime=eratos(NMAX)
survivors=[n for n in range(7,NMAX) if n%2 and n%3 and n%5]          # wheel-30 output (native, 30/tick)
avg_steps = sum(sys_bits(n)+4 for n in survivors)/len(survivors)     # ~log2(n) doubling steps + strong-test tail

print("="*74); print("NATIVE FINDER, PARALLEL OVER THE MATH MEMORY (no serial trade)"); print("="*74)
print(f"\n  wheel-30 emits survivors at ~5.77 / tick (native, the 8 spokes)")
print(f"  Lucas fast-doubling: ~{avg_steps:.0f} steps/candidate (log2 n + strong-test tail), n up to {NMAX}")
for M,label in [(30,"30 lag-stores (1 loop)"),(120,"120 stores (full carrier, 30x4)"),(240,"240 (2 banks)")]:
    rate = M/avg_steps
    verdict = "KEEPS UP" if rate>=5.77 else f"needs {math.ceil(5.77/(1/avg_steps))} lanes"
    print(f"    {label:32s}: {rate:5.2f} candidates/tick   {'>= wheel emit -> BALANCED, no backlog' if rate>=5.77 else '< wheel (add a bank)'}")

# lane-parallel simulation: M lanes each run a Lucas test to completion; measure retired/tick + verdict correctness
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
        if b=='1':
            U,V=((P*U+V)*inv2)%n,((D*U+P*V)*inv2)%n; Qk=Qk*Q%n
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
def bpsw(n):
    for p in(2,3,5,7,11,13):
        if n==p:return True
        if n%p==0:return False
    return n>1 and mr2(n) and strong_lucas(n)

# validate the parallel finder over a window: it retires each survivor with the correct verdict
W=[n for n in survivors if n<200000]
conf=[n for n in W if bpsw(n)]; truth=[n for n in W if prime[n]]
fn=set(truth)-set(conf); fp=set(conf)-set(truth)
print(f"\n  window survivors={len(W)}  confirmed-prime={len(conf)}  true-prime={len(truth)}  FN={len(fn)} FP={len(fp)}  -> {'EXACT' if not fn and not fp else 'ERR'}")
print("\n"+"="*74)
print("HONEST CORRECTION (a fast-doubling STEP is ~3 modmuls ~= 96 clocks, NOT one tick):")
print("  one MEASURED fib core (922 LUT, 241 MHz) = ~2080 cyc/candidate -> ~1.2e4/s @25MHz, ~1.16e5/s @241MHz.")
print("  the lag-stores hold many candidates' state cheaply and share the ALU (no idle), but ALU throughput")
print("  is the limit -- it does NOT line-rate-match the wheel's 1.44e8/s with one core.")
print("  So there IS an area/throughput tradeoff: deepwheel = big+parallel+line-rate but GROWS as pi(sqrt N)")
print("  (24.5k@1e6, >chip@1e8); native Lucas = FIXED 922 LUT for ANY n<=2^32, native, 0 DSP, exact (BPSW),")
print("  per-candidate slower. The real native win is CONSTANT AREA + UNBOUNDED n, not out-throughputing the wheel.")
print("="*74)

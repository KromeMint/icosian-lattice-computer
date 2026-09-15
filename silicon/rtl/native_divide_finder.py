#!/usr/bin/env python3
# The framework's NATIVE CHEAP DIVIDE: n mod p by a recurrence counter (add (step mod p), wrap by conditional
# subtract) -- never a hardware divider. The c7/c11/c13 lanes already do this for 7,11,13. Carry a counter for
# EVERY prime p <= sqrt(N) and the finder needs NO Miller-Rabin: a survivor (coprime to all p<=sqrt(N)) is
# prime BY CONSTRUCTION. Cost = pi(sqrt(N)) cheap counters, all advancing in parallel one wheel-step/tick;
# throughput = the full sieve rate (no 2783-cyc modexp). Here we validate exactness and report the counter cost.
import math, time
KNOWN_PI={10**4:1229,10**5:9592,10**6:78498,10**7:664579}

def primes_upto(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(hi) if s[i]]

def native_divide_pi(N):
    root=math.isqrt(N)
    counters=[p for p in primes_upto(root+1) if p>5]     # 2,3,5 are structural (the wheel); these are the cheap-divide lanes
    step=[30%p for p in counters]                        # +30 per wheel-turn, reduced by RECURRENCE not division
    # residue counters for a single advancing wheel stream, base start = 7 (first spoke >5)
    WHEEL=[1,7,11,13,17,19,23,29]
    # seed c_p = (start value) mod p  -- one modulo at INIT only (or precomputed constant in HW)
    count=3   # 2,3,5
    # iterate wheel blocks of 30; within each carry residues by recurrence
    base=0
    # residue of base(=0) for each counter, advanced by +30 each block via wrap (no division)
    cres=[0]*len(counters)
    t=time.time()
    while base < N:
        for w in WHEEL:
            n=base+w
            if n<2 or n>=N: continue
            if n<=5: continue
            struck=False
            for i,p in enumerate(counters):
                r=(cres[i]+ (w%p))              # residue of n = (base%p + w) ; base%p tracked in cres
                if r>=p: r-=p
                if r==0 and n!=p: struck=True; break
            if not struck: count+=1
        base+=30
        for i,p in enumerate(counters):          # advance base residues by +30 mod p  (recurrence wrap = cheap divide)
            cres[i]+=step[i]
            if cres[i]>=p: cres[i]-=p
    return count, len(counters), time.time()-t

print("="*74)
print("NATIVE CHEAP-DIVIDE FINDER  (residue-counter recurrence, NO Miller-Rabin, NO divider)")
print("="*74)
for N in [10**4,10**5,10**6]:
    pi,ncount,dt=native_divide_pi(N)
    ok = pi==KNOWN_PI[N]
    print(f"  N={N:>8}  pi={pi:>7}  known={KNOWN_PI[N]:>7}  {'EXACT (0 FN/0 FP)' if ok else 'MISMATCH'}"
          f"   cheap-divide counters = pi(sqrt N)-3 = {ncount:>4}   ({dt:.1f}s)")
print("\n  Each counter: a ceil(log2 p)-bit register + add(step) + conditional-subtract (the 'cheap divide').")
print("  All counters advance in PARALLEL, one wheel-step (30 integers) per tick -> full sieve throughput.")
print("  vs Miller-Rabin: 2783 cyc/candidate modexp REMOVED; survivors are prime by construction.")
print("  scaling: counters grow as pi(sqrt N) -- 10^6->168-ish, 10^8->1229, 10^12->~78498 (slow growth).")

#!/usr/bin/env python3
# Strong prime benchmarks we hadn't run: (1) prime-counting pi(N) exactness at SCALE vs the known values of
# the prime-counting function, both via a reference sieve AND via OUR finder method (wheel-30 survivors -> MR);
# (2) GOLDBACH verification (every even 4..N = p+q) -- a pairwise workload the sieve/finder hadn't been put to.
import sys, time
KNOWN_PI = {10**4:1229, 10**5:9592, 10**6:78498, 10**7:664579, 10**8:5761455}  # OEIS A006880

def eratos(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s

def mr(n):  # deterministic {2,3,5,7}
    if n<2: return False
    for p in (2,3,5,7):
        if n==p: return True
        if n%p==0: return False
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    for a in (2,3,5,7):
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True

print("="*74); print("BENCHMARK 1: pi(N) exactness at scale  (reference sieve vs known prime-counting fn)"); print("="*74)
sys.stdout.flush()
big=None; BIG=10**7
for N in [10**4,10**5,10**6,10**7,10**8]:
    t=time.time(); s=eratos(N); cnt=sum(s); dt=time.time()-t
    if N==BIG: big=s
    ok = (cnt==KNOWN_PI[N])
    print(f"  pi({N:>9}) = {cnt:>8}   known = {KNOWN_PI[N]:>8}   {'EXACT' if ok else 'MISMATCH'}   ({dt:.2f}s)")
    sys.stdout.flush()

print("\n"+"="*74); print("  OUR FINDER method (wheel-30 survivors -> Miller-Rabin) pi cross-check"); print("="*74)
def wheel_survivors(hi):
    out=[]
    for n in range(2,hi):
        r=n%30
        if n>5 and r in (1,7,11,13,17,19,23,29):
            if (n%7 and n%11 and n%13) or n in (7,11,13): out.append(n)
        elif n in (2,3,5): out.append(n)
    return out
for N in [10**6]:
    t=time.time(); sv=wheel_survivors(N); conf=sum(1 for n in sv if mr(n)); dt=time.time()-t
    print(f"  finder pi({N}) = {conf}   known = {KNOWN_PI[N]}   {'EXACT (0 FN/0 FP)' if conf==KNOWN_PI[N] else 'MISMATCH'}   ({dt:.2f}s)")
    sys.stdout.flush()

print("\n"+"="*74); print("BENCHMARK 2: GOLDBACH  (every even 4..N is a sum of two primes)"); print("="*74)
GN=10**6
prime = big if False else eratos(GN)
primes = [i for i in range(2,GN) if prime[i]]
pset = set(primes)
verified=0; fails=[]; max_minp=0; hardest=0
t=time.time()
for e in range(4, GN+1, 2):
    found=False
    for p in primes:              # smallest prime p with e-p prime
        if p> e//2: break
        if (e-p) in pset:
            found=True
            if p>max_minp: max_minp=p; hardest=e
            break
    if found: verified+=1
    else: fails.append(e)
dt=time.time()-t
print(f"  even numbers tested [4,{GN}] : {verified}")
print(f"  Goldbach failures              : {len(fails)}   -> {'CONJECTURE HOLDS on range' if not fails else fails[:8]}")
print(f"  largest 'smallest-prime' needed: p={max_minp} for 2k={hardest}   ({dt:.2f}s)")
print("\nSTRONG-PRIME-BENCH DONE")

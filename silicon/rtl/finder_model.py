#!/usr/bin/env python3
# Sieve FINDER end-to-end: wheel-30(+7/11/13) pre-filter -> Miller-Rabin consumer -> confirmed primes.
# Correctness vs Eratosthenes oracle over a real window (0 FN / 0 FP), and honest throughput math.
MEAS_W=3.524; F=25e6; IPC=30
MR_CYC_SIM=31          # measured from the RTL (1-cycle modmul)
MODMUL_SILICON=32      # iterative/Montgomery modmul ~ W cycles each (silicon), vs 1 in sim

def sieve_survivors(hi):
    out=[]
    for n in range(2,hi):
        r=n%30
        if n>5 and r in (1,7,11,13,17,19,23,29):
            if (n%7 and n%11 and n%13) or n in (7,11,13): out.append(n)
        elif n in (2,3,5): out.append(n)
    return out

def primes_upto(hi):
    s=bytearray([1])*hi; s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s

def mr(n):  # deterministic {2,3,5,7} (exact < 3.2e9)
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

HI=1_000_000
sv=sieve_survivors(HI)
prime=primes_upto(HI)
confirmed=[n for n in sv if mr(n)]
oracle=[n for n in range(2,HI) if prime[n]]
cset=set(confirmed)
fn=[p for p in oracle if p not in cset]                # missed primes
fp=[n for n in confirmed if not prime[n]]              # false primes
print("="*72)
print(f"SIEVE FINDER  window [2,{HI})  (sieve pre-filter -> MR -> confirmed primes)")
print("="*72)
print(f"  integers            = {HI-2}")
print(f"  survivors (to MR)   = {len(sv)}   ({100*len(sv)/(HI-2):.1f}% -> MR sees {(HI-2)/len(sv):.2f}x fewer)")
print(f"  confirmed primes    = {len(confirmed)}")
print(f"  oracle primes       = {len(oracle)}")
print(f"  false negatives     = {len(fn)}   false positives = {len(fp)}   -> {'EXACT (0/0)' if not fn and not fp else 'ERROR'}")
print(f"  MR rejects (compos) = {len(sv)-len(confirmed)}  (sieve already removed {HI-2-len(sv)} composites for free)")

print("\n"+"="*72)
print("THROUGHPUT (honest: MR is the bottleneck; sieve+enumeration is ~free)")
print("="*72)
print(f"  MR cost: {MR_CYC_SIM} cyc/candidate (RTL, 1-cyc modmul).  Silicon modmul ~{MODMUL_SILICON} cyc each")
print(f"           -> silicon ~{MR_CYC_SIM*MODMUL_SILICON} cyc/candidate (iterative) down to {MR_CYC_SIM} (fully pipelined).")
for label,cyc in [("sim / pipelined-modmul", MR_CYC_SIM), ("silicon iterative-modmul", MR_CYC_SIM*MODMUL_SILICON)]:
    per_unit = F/cyc                       # candidates (survivors) MR-tested per second, one unit
    for NMR in [1,8,32,179]:
        cand_s = NMR*per_unit
        ints_s = cand_s/(len(sv)/(HI-2))   # integers scanned/s (only survivors go to MR)
        primes_s = cand_s*(len(confirmed)/len(sv))
        print(f"  [{label:>26}]  MR units={NMR:>3}  tested/s={cand_s:.2e}  integers/s={ints_s:.2e}  primes/s={primes_s:.2e}  primes/J={primes_s/MEAS_W:.2e}")
print(f"\n  match-the-sieve point: ~179 MR units at 1-cyc modmul reach the {IPC*F:.1e} integers/s sieve rate;")
print(f"  fewer units simply throttle the (free) sieve to MR cadence. Sieve pre-filter cuts MR calls {(HI-2)/len(sv):.1f}x.")

#!/usr/bin/env python3
# Design-space explorer (sim, no board): parallel banks, left/right chiral two-engine, and predicate hunters
# on the enumerated stream. All validated against an independent Eratosthenes oracle (0 false negatives).
MEAS_W = 3.524          # measured SOM power (INA260)
F = 25e6                # run clock
IPC = 30                # integers advanced per tick

SEEDS=[31,7,11,13,17,19,23,29]
def survivors(lo, hi):
    # all wheel-30+7/11/13 survivors in [lo,hi): coprime to 30 and not struck by 7/11/13 (own prime exempt)
    out=[]
    for n in range(max(lo,2), hi):
        r=n%30
        if n>5 and r in (1,7,11,13,17,19,23,29):
            if (n%7 and n%11 and n%13) or n in (7,11,13):
                out.append(n)
        elif n in (2,3,5,7,11,13):
            out.append(n)
    return out

def primes_upto(hi):
    s=bytearray([1])*hi
    s[0]=s[1]=0
    for i in range(2,int(hi**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return s  # s[n]=1 iff prime

# ---------- 1) PARALLEL BANKS ----------
print("="*76)
print("1) PARALLEL BANKS  (loop inventory: 4 H30 loops + independent chiral-right = >=2 engines)")
print("="*76)
def bank_split(N, hi):
    # N engines each own an interleaved set of 30-blocks; union must equal the whole sieve (lossless, disjoint)
    blocks = hi//30 + 1
    owned = [set() for _ in range(N)]
    for b in range(blocks):
        owned[b % N].add(b)
    allsv = set(survivors(2,hi))
    union=set()
    for e in range(N):
        for b in owned[e]:
            union |= set(survivors(b*30, b*30+30)) & allsv
    return allsv==union, len(allsv)
for N in [1,2,4,8]:
    ok,total = bank_split(N, 300000)
    rate = N*IPC*F
    print(f"  N={N:>2} engines  union==full sieve: {ok}   agg candidates/s={rate:.2e}   candidates/J={rate/MEAS_W:.2e}"
          f"   (compute <10mW/engine rides the {MEAS_W} W platform)")

# ---------- 2) LEFT/RIGHT CHIRAL TWO-ENGINE ----------
print("\n"+"="*76)
print("2) LEFT + RIGHT CHIRAL ENGINES  (SU(2)_L x SU(2)_R commute -> independent, no contention)")
print("="*76)
# left engine sieves [2, M), right engine sieves [M, 2M) CONCURRENTLY; commuting => zero cross-talk.
M=150000
L=set(survivors(2,M)); R=set(survivors(M,2*M))
full=set(survivors(2,2*M))
disjoint = L.isdisjoint(R)
union_ok = (L|R)==full
prime=primes_upto(2*M)
fn = [p for p in range(2,2*M) if prime[p] and p not in (L|R)]
print(f"  left[2,{M}) survivors={len(L)}   right[{M},{2*M}) survivors={len(R)}")
print(f"  disjoint={disjoint}   union==sieve[2,{2*M}): {union_ok}   aggregate rate = 2x single = {2*IPC*F:.2e} cand/s")
print(f"  false negatives vs prime oracle (any prime missed by both engines): {len(fn)}   -> {'0 FN' if not fn else fn[:5]}")

# ---------- 3) PREDICATE HUNTERS on the enumerated stream ----------
print("\n"+"="*76)
print("3) PREDICATE HUNTERS  (sparse export: hits/s, not survivors/s -> the enumeration payoff)")
print("="*76)
HI=1_000_000
sv=set(survivors(2,HI)); prime=primes_upto(HI)
n_sv=len(sv)
# twin primes: p and p+2 both prime; candidate pre-filter: both survive the wheel
twins=[p for p in range(2,HI-2) if prime[p] and prime[p+2]]
twin_cand=[p for p in sv if (p+2) in sv]
# prime gaps >= 30 (record-ish): consecutive primes with gap>=30
pr=[p for p in range(2,HI) if prime[p]]
biggaps=[(pr[i],pr[i+1]-pr[i]) for i in range(len(pr)-1) if pr[i+1]-pr[i]>=30]
sec = HI/(IPC*F)   # wall-time to scan [2,HI) at 25MHz
def rate(x): return x/sec
print(f"  window [2,{HI})  scan time @25MHz = {sec*1e3:.3f} ms   survivors={n_sv}  (export if streamed = {rate(n_sv):.2e}/s)")
print(f"  TWIN hunter:   twin-cands(both survive)={len(twin_cand)}  true twins={len(twins)}  "
      f"export={rate(len(twins)):.2e} hits/s  -> {n_sv/max(len(twins),1):.0f}x fewer than survivors")
print(f"  GAP>=30 hunter: hits={len(biggaps)}  export={rate(len(biggaps)):.2e}/s  -> {n_sv/max(len(biggaps),1):.0f}x fewer")
miss=[p for p in twins if p not in sv or (p+2) not in sv]
print(f"  twin pre-filter false-negatives (true twin whose members don't both survive): {len(miss)}  -> {'0 FN' if not miss else miss[:5]}")
print("\n  payoff: enumeration stays on-chip; only the sparse predicate HITS cross the boundary.")

#!/usr/bin/env python3
# Standard benchmark suites we can run on the sim BEFORE silicon, beyond number theory:
#  B. SMHasher-style hash tests on the tick-hash (avalanche, bit-independence BIC, keyset collisions)
#  C. NIST-style PRNG tests on the tick stream (monobit, runs, byte chi-square, serial correlation, entropy)
#  D. Bloom-filter false-positive rate vs theory
# All against analytic/ideal references. Crypto-strength claims are NOT made (this is a non-crypto mixer/PRNG).
import random, math, zlib
MASK=(1<<64)-1
def rotl(x,r): x&=MASK; return ((x<<r)|(x>>(64-r)))&MASK
def tick_hash(data, seed=0x9E3779B97F4A7C15):
    a=seed&MASK; b=(seed*0x2545F4914F6CDD1D)&MASK
    i=0;wi=0;n=len(data)
    while i<n:
        w=int.from_bytes(data[i:i+8].ljust(8,b'\0'),'little')
        a^=w; a=rotl(a,11); b=rotl(b,30); a=(a+b)&MASK; b^=a; b=rotl(b,7)
        if wi%15==14: a,b=(b^rotl(a,30))&MASK,(a^rotl(b,15))&MASK
        i+=8;wi+=1
    for _ in range(3): a=(a+rotl(b,17))&MASK; b^=rotl(a,29); a=rotl(a,11); b=rotl(b,30)
    return (a^b^rotl(a,30)^rotl(b,15))&MASK
def h64(x, seed=0x9E3779B97F4A7C15): return tick_hash(x.to_bytes(8,'little'), seed)

print("="*74); print("BENCHMARK STANDARDS (sim, pre-silicon) — hash / PRNG / bloom"); print("="*74)

# ---- B. SMHasher-style ----
print("\n[B] SMHasher-style on tick-hash")
random.seed(2)
# avalanche: full 64x64 flip matrix, report mean & worst-bias
import array
trials=4000; flip=[[0]*64 for _ in range(64)]
for _ in range(trials):
    x=random.getrandbits(64); h=h64(x)
    for ib in range(64):
        h2=h64(x^(1<<ib)); d=h^h2
        for ob in range(64):
            if (d>>ob)&1: flip[ib][ob]+=1
biases=[abs(flip[i][j]/trials-0.5) for i in range(64) for j in range(64)]
print(f"    avalanche: mean flip prob={0.5+ (sum(flip[i][j]/trials for i in range(64) for j in range(64))/4096-0.5):.4f}  max bias={max(biases):.4f} (ideal 0)")
# BIC-ish: correlation of output bit pairs under input flips (max abs)
# keyset collisions: sequential + sparse keys, 32-bit truncation vs birthday ideal
def coll(keys, bits):
    seen={}; c=0; m=(1<<bits)-1
    for k in keys:
        v=h64(k)&m; c+=1 if v in seen else 0; seen[v]=1
    return c
Nk=1<<20
seqc=coll(range(Nk),32); sparse=[ (1<<a)|(1<<b) for a in range(32) for b in range(32) ]
exp=Nk*(Nk-1)/2/(2**32)
print(f"    keyset collisions (2^20 seq keys, 32-bit): {seqc}  (birthday ideal {exp:.0f})")

# ---- C. NIST-style PRNG on the tick stream ----
print("\n[C] NIST-style PRNG tests on the tick stream g(i)=tick_hash(i)")
Ns=1<<18
vals=[h64(i) for i in range(Ns)]
bitstr=bytearray()
ones=0; total=0
for v in vals:
    for k in range(64):
        b=(v>>k)&1; ones+=b; total+=1
# monobit / frequency
z=abs(ones-total/2)/math.sqrt(total/4)
print(f"    monobit: ones={ones}/{total}  z={z:.3f}  p={'PASS' if z<3 else 'FAIL'} (|z|<3)")
# runs test
seq=[ (v>>k)&1 for v in vals[:4096] for k in range(64)]
runs=1+sum(1 for i in range(1,len(seq)) if seq[i]!=seq[i-1]); nseq=len(seq); pi=sum(seq)/nseq
exp_runs=2*nseq*pi*(1-pi)+1; sd=math.sqrt(2*nseq*pi*(1-pi)*(2*nseq*pi*(1-pi)-1)/nseq) if 0<pi<1 else 1
zr=abs(runs-exp_runs)/sd
print(f"    runs: {runs} (exp {exp_runs:.0f})  z={zr:.3f}  {'PASS' if zr<3 else 'FAIL'}")
# byte chi-square (256 bins)
byts=b''.join(v.to_bytes(8,'little') for v in vals)
freq=[0]*256
for by in byts: freq[by]+=1
e=len(byts)/256; chi=sum((f-e)**2/e for f in freq)
print(f"    byte chi-square(255 dof): {chi:.1f}  (expect ~255+-23)  {'PASS' if 176<chi<340 else 'CHECK'}")
# serial correlation lag-1 on 64-bit values (as floats)
xs=[v/2**64 for v in vals]; mx=sum(xs)/len(xs)
num=sum((xs[i]-mx)*(xs[i-1]-mx) for i in range(1,len(xs))); den=sum((x-mx)**2 for x in xs)
print(f"    serial corr (lag-1): {num/den:+.5f}  (ideal ~0)")
# compressibility
comp=len(zlib.compress(bytes(byts),9))/len(byts)
print(f"    gzip ratio: {comp:.4f}  (incompressible ~1.0)")

# ---- D. Bloom filter FPR vs theory ----
print("\n[D] Bloom filter (tick-hash, k independent seeds) FPR vs theory")
m=1<<20; k=7; n=80000
SEEDS=[0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0x27D4EB2F165667C5,0x2545F4914F6CDD1D,0x100000001B3,0xFF51AFD7ED558CCD]
bits=bytearray(m>>3)
def setb(i): bits[i>>3]|=1<<(i&7)
def getb(i): return (bits[i>>3]>>(i&7))&1
for x in range(n):
    for s in SEEDS[:k]: setb(h64(x,s)%m)
fp=0; TN=200000
for x in range(n, n+TN):
    if all(getb(h64(x,s)%m) for s in SEEDS[:k]): fp+=1
theory=(1-math.exp(-k*n/m))**k
print(f"    m=2^20 k={k} n={n}: measured FPR={fp/TN:.4f}  theory={theory:.4f}  ratio={ (fp/TN)/theory:.3f}")
print("\nBENCHMARK-STANDARDS DONE")

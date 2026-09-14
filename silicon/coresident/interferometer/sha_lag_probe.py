#!/usr/bin/env python3
# CO's vector: multiple node samplings compared ACROSS TICK LAG. The tick preserves overlap (isometry), so
# same-lag-both-sides is trivial; the informative observable is the RELATIVE-lag cross-overlap:
#   L(k) = mean_i dot( node_i(m), C^k[ node_i(m') ] )   over the 32 sampled digest nodes, k=0..29.
# This asks: is there a preferred relative rotation (a lag resonance) between 1-bit-NEIGHBOR digests that
# the INDEPENDENT-pair null doesn't have? Per-lag z-score; a spike at some k* = periodic structure the
# zero-lag avalanche can't see. Controlled by the independent null in the same pipeline.
import hashlib, os, math, statistics, random
HERE=os.path.dirname(os.path.abspath(__file__)); phi=(1+5**0.5)/2
U=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)) or 1.0; U.append([c/n for c in v])
def dot(i,j): return sum(U[i][k]*U[j][k] for k in range(4))
C=[int(x,16) for x in open(os.path.join(HERE,"rom_tick.hex")).read().split()]      # tick permutation C[n]
Ck=[list(range(120))]                                                              # Ck[k][n] = C^k(n)
for k in range(1,30): Ck.append([C[Ck[k-1][n]] for n in range(120)])
K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]
H0=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]; M=0xffffffff
def rr(x,n): return ((x>>n)|(x<<(32-n)))&M
def sha_rounds(msg,R):
    b=bytearray(msg); ml=len(b)*8; b.append(0x80)
    while len(b)%64!=56: b.append(0)
    b+=ml.to_bytes(8,'big'); W=[int.from_bytes(b[i:i+4],'big') for i in range(0,64,4)]
    for i in range(16,64):
        s0=rr(W[i-15],7)^rr(W[i-15],18)^(W[i-15]>>3); s1=rr(W[i-2],17)^rr(W[i-2],19)^(W[i-2]>>10)
        W.append((W[i-16]+s0+W[i-7]+s1)&M)
    a,bb,c,d,e,f,g,h=H0
    for i in range(R):
        S1=rr(e,6)^rr(e,11)^rr(e,25); ch=(e&f)^((~e&M)&g); t1=(h+S1+ch+K[i]+W[i])&M
        S0=rr(a,2)^rr(a,13)^rr(a,22); mj=(a&bb)^(a&c)^(bb&c); t2=(S0+mj)&M
        h,g,f,e,d,c,bb,a=g,f,e,(d+t1)&M,c,bb,a,(t1+t2)&M
    return b''.join(((x+y)&M).to_bytes(4,'big') for x,y in zip(H0,[a,bb,c,d,e,f,g,h]))
assert sha_rounds(b"abc",64)==hashlib.sha256(b"abc").digest()
def nds(dig): return [dig[k]%120 for k in range(32)]
def lagprofile(dA,dB):                      # L(k) for k=0..29
    nA=nds(dA); nB=nds(dB)
    return [sum(dot(nA[i],Ck[k][nB[i]]) for i in range(32))/32.0 for k in range(30)]
random.seed(11); N=8000
def se(xs): return statistics.pstdev(xs)/math.sqrt(len(xs))
print(f"relative-lag cross-overlap L(k): 1-bit NEIGHBOR vs INDEPENDENT null, per-lag z (N={N}/cell)")
for R in [8,12,64]:
    acc_n=[[] for _ in range(30)]; acc_i=[[] for _ in range(30)]
    for _ in range(N):
        m=os.urandom(16); bit=random.randrange(len(m)*8)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        dA=sha_rounds(m,R); dB=sha_rounds(m2,R); dX=sha_rounds(os.urandom(16),R); dY=sha_rounds(os.urandom(16),R)
        Ln=lagprofile(dA,dB); Li=lagprofile(dX,dY)
        for k in range(30): acc_n[k].append(Ln[k]); acc_i[k].append(Li[k])
    zs=[]
    for k in range(30):
        mn=statistics.mean(acc_n[k]); mi=statistics.mean(acc_i[k])
        z=(mn-mi)/math.sqrt(se(acc_n[k])**2+se(acc_i[k])**2)
        zs.append((abs(z),k,z))
    zs.sort(reverse=True)
    top=zs[0]
    print(f"  R={R:>2}: max |z| over 30 lags = {top[0]:.2f} at lag k={top[1]} (signed z={top[2]:+.2f}); "
          f"next two: k={zs[1][1]}(z={zs[1][2]:+.2f}) k={zs[2][1]}(z={zs[2][2]:+.2f})")
print("\n|z|<~3 at all lags -> null in the lag domain too. a lone |z|>~4 at a specific k* (esp. reduced-round)")
print("would be a lag resonance = periodic structure. NOTE 30 lags tested -> expect ~1 hit near |z|~2.5 by chance.")

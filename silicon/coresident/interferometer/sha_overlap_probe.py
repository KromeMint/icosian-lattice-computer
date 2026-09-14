#!/usr/bin/env python3
# FIRST-LOOK (exploratory, uncommitted): the OVERLAP-CORRELATION lens on reduced-round SHA-256, in sim.
# Question: does the exact icosian golden-overlap metric detect output correlation that BIT-HAMMING avalanche
# misses -- and to how many rounds? Honest framing: measurement instrument, not a break. Controls welded on.
#
# Method (avalanche in the golden-overlap metric vs Hamming):
#   * reduced-round SHA-256 compression, R rounds (R=64 == real SHA, sanity-checked vs hashlib).
#   * encode a 32-byte digest as 32 carrier nodes (byte % 120) -> unit 4-vectors from machine_init.hex.
#   * for N random messages m and a 1-bit-flip neighbor m': overlap_R = mean_i dot(U[node_i(dR(m))], U[node_i(dR(m'))]).
#     good hash -> outputs independent -> overlap ~ 0 (null); structure -> overlap biased away from 0.
#   * CONTROLS: (a) R=64 real SHA = the null reference; (b) random relabel of the byte->node map (a true
#     structural signal should be basis-agnostic; a pure encoding artifact moves with the relabel).
import hashlib, os, math, statistics
HERE=os.path.dirname(os.path.abspath(__file__))
# --- carrier unit 4-vectors ---
phi=(1+5**0.5)/2; U=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)) or 1.0; U.append([c/n for c in v])
assert len(U)==120
def dot(i,j): return sum(U[i][k]*U[j][k] for k in range(4))

# --- reduced-round SHA-256 (single block, msg<=55 bytes) ---
K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]
H0=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]
M=0xffffffff
def rr(x,n): return ((x>>n)|(x<<(32-n)))&M
def sha_rounds(msg, R):
    b=bytearray(msg); ml=len(b)*8; b.append(0x80)
    while len(b)%64!=56: b.append(0)
    b+=ml.to_bytes(8,'big')
    W=[int.from_bytes(b[i:i+4],'big') for i in range(0,64,4)]
    for i in range(16,64):
        s0=rr(W[i-15],7)^rr(W[i-15],18)^(W[i-15]>>3); s1=rr(W[i-2],17)^rr(W[i-2],19)^(W[i-2]>>10)
        W.append((W[i-16]+s0+W[i-7]+s1)&M)
    a,bb,c,d,e,f,g,h=H0
    for i in range(R):
        S1=rr(e,6)^rr(e,11)^rr(e,25); ch=(e&f)^((~e&M)&g); t1=(h+S1+ch+K[i]+W[i])&M
        S0=rr(a,2)^rr(a,13)^rr(a,22); mj=(a&bb)^(a&c)^(bb&c); t2=(S0+mj)&M
        h,g,f,e,d,c,bb,a=g,f,e,(d+t1)&M,c,bb,a,(t1+t2)&M
    H=[(x+y)&M for x,y in zip(H0,[a,bb,c,d,e,f,g,h])]
    return b''.join(x.to_bytes(4,'big') for x in H)
assert sha_rounds(b"abc",64)==hashlib.sha256(b"abc").digest(), "reduced-round SHA-256 (R=64) must match hashlib"

def nodes(dig, relabel=None):
    idx=[dig[k]%120 for k in range(32)]
    return [relabel[i] for i in idx] if relabel else idx
def overlap_pair(dA, dB, relabel=None):
    nA=nodes(dA,relabel); nB=nodes(dB,relabel)
    return sum(dot(nA[k],nB[k]) for k in range(32))/32.0
def hamming(dA,dB):
    return sum(bin(x^y).count("1") for x,y in zip(dA,dB))/256.0

import random; random.seed(1)
N=1500
relabel=list(range(120)); random.shuffle(relabel)
print(f"reduced-round SHA-256 golden-OVERLAP avalanche vs Hamming ({N} msgs, 1-bit flip). null(overlap)~0, null(hamming)~0.5")
print(f"{'R':>3} {'overlap':>9} {'|overlap|relabel':>16} {'hamming':>9}")
for R in [1,2,3,4,6,8,12,16,24,32,48,64]:
    ov=[]; ovr=[]; ham=[]
    for _ in range(N):
        m=os.urandom(16); bit=random.randrange(len(m)*8)
        m2=bytes(mb ^ (1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        dA=sha_rounds(m,R); dB=sha_rounds(m2,R)
        ov.append(overlap_pair(dA,dB)); ovr.append(overlap_pair(dA,dB,relabel)); ham.append(hamming(dA,dB))
    print(f"{R:>3} {statistics.mean(ov):>9.4f} {statistics.mean(ovr):>16.4f} {statistics.mean(ham):>9.4f}")
print("\nread: overlap should decay from strongly-correlated (low R) toward ~0 as rounds diffuse; the round")
print("where it hits ~0 vs where Hamming hits ~0.5 tells us if the golden lens sees structure Hamming misses.")
print("relabel column is the control: if the signal tracks it, we're measuring the ENCODING, not SHA.")

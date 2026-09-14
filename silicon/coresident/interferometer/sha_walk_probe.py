#!/usr/bin/env python3
# FIRST-LOOK 2 (exploratory): a NON-Hamming-equivalent encoding -- the group WALK. Each digest byte is a
# group-multiply step on 2I (non-abelian), so the endpoint couples ALL bytes by order+interaction, not
# per-position. Overlap of the walk-endpoints of m and its 1-bit neighbor across reduced-round SHA-256.
# If the golden lens sees algebraic structure that bit-Hamming misses, the walk-overlap stays non-null
# PAST the round where Hamming (and the trivial byte-overlap) saturate. Controls: relabel the byte->node map.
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
def qmul(a,b):
    return [a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
            a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]]
def nearest(v):
    best=-9; bi=0
    for k in range(120):
        d=sum(v[i]*U[k][i] for i in range(4))
        if d>best: best=d; bi=k
    return bi
Mt=[[nearest(qmul(U[i],U[j])) for j in range(120)] for i in range(120)]     # M[i][j] = i*j  (2I Cayley)
ident=nearest([1.0,0,0,0])
# reduced-round SHA-256 (single block, msg<=55B), sanity-checked vs hashlib at R=64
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
    H=[(x+y)&M for x,y in zip(H0,[a,bb,c,d,e,f,g,h])]
    return b''.join(x.to_bytes(4,'big') for x in H)
assert sha_rounds(b"abc",64)==hashlib.sha256(b"abc").digest()
def walk(dig, relabel=None):
    s=ident
    for by in dig:
        node = relabel[by%120] if relabel else by%120
        s=Mt[s][node]
    return s
def byte_ov(dA,dB): return sum(dot(dA[k]%120,dB[k]%120) for k in range(32))/32.0   # Hamming-equiv baseline
def hamming(dA,dB): return sum(bin(x^y).count("1") for x,y in zip(dA,dB))/256.0

random.seed(2); N=1500
relabel=list(range(120)); random.shuffle(relabel)
# null for walk-overlap = mean overlap of independent walk endpoints (measure via R=64 pairs of unrelated msgs)
nullw=statistics.mean(dot(walk(sha_rounds(os.urandom(16),64)),walk(sha_rounds(os.urandom(16),64))) for _ in range(N))
print(f"group-WALK overlap avalanche (non-Hamming encoding), {N} msgs, 1-bit flip.  walk-null~{nullw:.4f}")
print(f"{'R':>3} {'walk_ov':>9} {'walk_relabel':>13} {'byte_ov(Hamm)':>14} {'hamming':>9}")
for R in [1,2,3,4,6,8,12,16,24,32,48,64]:
    wo=[];wr=[];bo=[];hm=[]
    for _ in range(N):
        m=os.urandom(16); bit=random.randrange(len(m)*8)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        dA=sha_rounds(m,R); dB=sha_rounds(m2,R)
        wo.append(dot(walk(dA),walk(dB))); wr.append(dot(walk(dA,relabel),walk(dB,relabel)))
        bo.append(byte_ov(dA,dB)); hm.append(hamming(dA,dB))
    print(f"{R:>3} {statistics.mean(wo):>9.4f} {statistics.mean(wr):>13.4f} {statistics.mean(bo):>14.4f} {statistics.mean(hm):>9.4f}")
print(f"\nread: does walk_ov stay away from its null (~{nullw:.3f}) PAST the round where hamming hits 0.5 and")
print("byte_ov hits ~0? if yes -> the non-abelian walk sees structure bit-Hamming misses. if it dies at the")
print("same round -> honest null: SHA diffuses in this basis too, no edge. relabel = encoding-artifact control.")

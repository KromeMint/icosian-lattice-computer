#!/usr/bin/env python3
# Resolve "null vs undetected": high-N Hamming neighbor-vs-independent z per round. At N=2e5 the SE is tiny,
# so a real residual bias shows (z grows ~sqrt(N)) and a true null stays O(1). Finds the TRUE round where
# 1-bit-neighbor output correlation vanishes below a tight bound -- no more eyeballing small z's as "null".
import hashlib, os, math, statistics, random
K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]
H0=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];M=0xffffffff
def rr(x,n): return ((x>>n)|(x<<(32-n)))&M
def sha_rounds(msg,R):
    b=bytearray(msg);ml=len(b)*8;b.append(0x80)
    while len(b)%64!=56:b.append(0)
    b+=ml.to_bytes(8,'big');W=[int.from_bytes(b[i:i+4],'big') for i in range(0,64,4)]
    for i in range(16,64):
        s0=rr(W[i-15],7)^rr(W[i-15],18)^(W[i-15]>>3);s1=rr(W[i-2],17)^rr(W[i-2],19)^(W[i-2]>>10)
        W.append((W[i-16]+s0+W[i-7]+s1)&M)
    a,bb,c,d,e,f,g,h=H0
    for i in range(R):
        S1=rr(e,6)^rr(e,11)^rr(e,25);ch=(e&f)^((~e&M)&g);t1=(h+S1+ch+K[i]+W[i])&M
        S0=rr(a,2)^rr(a,13)^rr(a,22);mj=(a&bb)^(a&c)^(bb&c);t2=(S0+mj)&M
        h,g,f,e,d,c,bb,a=g,f,e,(d+t1)&M,c,bb,a,(t1+t2)&M
    return b''.join(((x+y)&M).to_bytes(4,'big') for x,y in zip(H0,[a,bb,c,d,e,f,g,h]))
assert sha_rounds(b"abc",64)==hashlib.sha256(b"abc").digest()
POP=[bin(i).count("1") for i in range(256)]
def ham(dA,dB): return sum(POP[x^y] for x,y in zip(dA,dB))
random.seed(101); N=200000
print(f"high-N Hamming cliff (N={N}/cell). z = (neighbor - independent)/SE.  |z|>~4 = real residual, else null.")
print(f"{'R':>3} {'mean_neigh':>11} {'mean_indep':>11} {'z':>9}")
for R in [9,10,11,12,13,14,16]:
    sn=0.0;sn2=0.0;si=0.0;si2=0.0
    for _ in range(N):
        m=os.urandom(16);bit=random.randrange(128)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        hn=ham(sha_rounds(m,R),sha_rounds(m2,R)); hi=ham(sha_rounds(os.urandom(16),R),sha_rounds(os.urandom(16),R))
        sn+=hn;sn2+=hn*hn;si+=hi;si2+=hi*hi
    mn=sn/N; vn=sn2/N-mn*mn; mi=si/N; vi=si2/N-mi*mi
    z=(mn-mi)/math.sqrt(vn/N+vi/N)
    print(f"{R:>3} {mn:>11.4f} {mi:>11.4f} {z:>9.2f}")
print("\ncliff = highest R with |z|>~4. beyond it: neighbor==independent to within a tight bound -> measured null.")

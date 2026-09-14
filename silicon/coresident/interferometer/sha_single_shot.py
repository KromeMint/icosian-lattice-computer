#!/usr/bin/env python3
# "1 carrier node, quaternion, normalized to phi -- a single shot": map the WHOLE 256-bit digest to ONE
# phi-native quaternion: the 8 32-bit words -> four golden components (a + b*phi), a_i=word[2i]-2^31,
# b_i=word[2i+1]-2^31 -> 4-vector -> normalize -> nearest carrier node. One state per digest.
# Measure BOTH: (A) cliff -- does single-shot overlap of 1-bit neighbors beat independent past R9?
#              (B) the interesting info -- how the digest lands on the carrier (nearest-node coverage vs uniform).
import hashlib, os, math, random
HERE=os.path.dirname(os.path.abspath(__file__)); phi=(1+5**0.5)/2
U=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)) or 1.0; U.append([c/n for c in v])
def nearest(v):
    best=-9;bi=0
    for k in range(120):
        d=v[0]*U[k][0]+v[1]*U[k][1]+v[2]*U[k][2]+v[3]*U[k][3]
        if d>best:best=d;bi=k
    return bi
def dot(i,j): return sum(U[i][k]*U[j][k] for k in range(4))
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
    return [((x+y)&M) for x,y in zip(H0,[a,bb,c,d,e,f,g,h])]     # 8 words
B=2**31
def qstate(words):
    comps=[(words[2*i]-B)+(words[2*i+1]-B)*phi for i in range(4)]
    n=math.sqrt(sum(c*c for c in comps)) or 1.0
    return [c/n for c in comps]
def node(words): return nearest(qstate(words))
# sanity
assert sha_rounds(b"abc",64)==[int.from_bytes(hashlib.sha256(b"abc").digest()[i:i+4],'big') for i in range(0,32,4)]
random.seed(505)
print("(A) single-shot phi-quaternion overlap, neighbor-vs-independent z (does it beat the cliff?)")
print(f"{'R':>3} {'z_overlap':>10}")
N=50000
for R in [8,9,10,11,12]:
    sn=0.0;sn2=0.0;si=0.0;si2=0.0
    for _ in range(N):
        m=os.urandom(16);bit=random.randrange(128)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        qn=sum(a*b for a,b in zip(qstate(sha_rounds(m,R)),qstate(sha_rounds(m2,R))))
        qi=sum(a*b for a,b in zip(qstate(sha_rounds(os.urandom(16),R)),qstate(sha_rounds(os.urandom(16),R))))
        sn+=qn;sn2+=qn*qn;si+=qi;si2+=qi*qi
    mn=sn/N;vn=sn2/N-mn*mn;mi=si/N;vi=si2/N-mi*mi
    print(f"{R:>3} {(mn-mi)/math.sqrt(vn/N+vi/N):>10.2f}")
print("\n(B) interesting info: where full SHA-256 digests land on the carrier (nearest-node coverage, M=200000)")
M2=200000; hist=[0]*120
for _ in range(M2): hist[node(sha_rounds(os.urandom(16),64))]+=1
exp=M2/120.0; chi2=sum((h-exp)**2/exp for h in hist)
hit=sum(1 for h in hist if h>0); mn_h=min(hist); mx_h=max(hist)
print(f"    nodes hit = {hit}/120; per-node count min={mn_h} max={mx_h} exp={exp:.0f}; chi2={chi2:.1f} (120 bins -> ~119 dof, null mean~119, |chi2-119|>>~30 = non-uniform)")

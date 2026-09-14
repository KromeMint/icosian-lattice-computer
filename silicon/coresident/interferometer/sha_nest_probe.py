#!/usr/bin/env python3
# CO's vector: look in the NESTING. Project digest nodes onto coarse cosets of the subgroup chain
# 2I(120) > 2T(24) > Q8(8), and test position-wise SAME-COSET agreement (neighbor vs independent) round by
# round. Coarser bins concentrate a reduced-round signal -> more DETECTION POWER; the question is whether
# that power crosses the ~R9 diffusion cliff where flat-node / Hamming go blind. (Data-processing caps it:
# a function of a null digest is null -- so full rounds must be null; only reduced-round power can differ.)
import hashlib, os, math, statistics, random
HERE=os.path.dirname(os.path.abspath(__file__)); phi=(1+5**0.5)/2
U=[]; RAW=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)) or 1.0; U.append([c/n for c in v]); RAW.append(L)
def qmul(a,b):
    return [a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
            a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]]
def nearest(v):
    best=-9;bi=0
    for k in range(120):
        d=sum(v[i]*U[k][i] for i in range(4))
        if d>best:best=d;bi=k
    return bi
Mt=[[nearest(qmul(U[i],U[j])) for j in range(120)] for i in range(120)]
ident=nearest([1.0,0,0,0])
# 2T = the 24 phi-FREE (Hurwitz) nodes: zero phi-part on all 4 quaternion components (b-parts = 0).
def phifree(n): return RAW[n][1]==0 and RAW[n][3]==0 and RAW[n][5]==0 and RAW[n][7]==0
T2=set(n for n in range(120) if phifree(n))
# Q8 = the 8 phi-free nodes with exactly ONE nonzero component (+-1,+-i,+-j,+-k)
Q8=set(n for n in T2 if sum(1 for c in (0,2,4,6) if RAW[n][c]!=0)==1)
assert len(T2)==24, f"|2T|={len(T2)}"; assert len(Q8)==8, f"|Q8|={len(Q8)}"
def cosets(Ksub):
    Ks=sorted(Ksub); rep={}
    for g in range(120): rep[g]=min(Mt[g][k] for k in Ks)   # left coset gK, canonical = min element
    reps=sorted(set(rep.values())); idx={r:i for i,r in enumerate(reps)}
    return [idx[rep[g]] for g in range(120)], len(reps)
c2T,n2T = cosets(T2)      # 5 cosets
cQ8,nQ8 = cosets(Q8)      # 15 cosets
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
def nds(dig): return [dig[k]%120 for k in range(32)]
def agree(nA,nB,lab): return sum(1 for i in range(32) if lab[nA[i]]==lab[nB[i]])/32.0
def ham(dA,dB): return sum(bin(x^y).count("1") for x,y in zip(dA,dB))/256.0
def se(xs): return statistics.pstdev(xs)/math.sqrt(len(xs))
def zof(a,b):
    d=math.sqrt(se(a)**2+se(b)**2)
    return 0.0 if d==0 else (statistics.mean(a)-statistics.mean(b))/d
random.seed(23); N=8000
print(f"NESTING coset-agreement vs Hamming, neighbor-vs-independent z (N={N}). 2T=5 cosets, Q8=15 cosets.")
print(f"{'R':>3} {'z_ham':>7} {'z_2T(5)':>9} {'z_Q8(15)':>10} {'z_node(120)':>12}")
for R in [8,9,10,11,12]:
    hn=[];hi=[];a2n=[];a2i=[];aqn=[];aqi=[];ann=[];ani=[]
    lab_node=list(range(120))
    for _ in range(N):
        m=os.urandom(16);bit=random.randrange(len(m)*8)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        dA=sha_rounds(m,R);dB=sha_rounds(m2,R);dX=sha_rounds(os.urandom(16),R);dY=sha_rounds(os.urandom(16),R)
        nA=nds(dA);nB=nds(dB);nX=nds(dX);nY=nds(dY)
        hn.append(ham(dA,dB));hi.append(ham(dX,dY))
        a2n.append(agree(nA,nB,c2T));a2i.append(agree(nX,nY,c2T))
        aqn.append(agree(nA,nB,cQ8));aqi.append(agree(nX,nY,cQ8))
        ann.append(agree(nA,nB,lab_node));ani.append(agree(nX,nY,lab_node))
    print(f"{R:>3} {zof(hn,hi):>7.2f} {zof(a2n,a2i):>9.2f} {zof(aqn,aqi):>10.2f} {zof(ann,ani):>12.2f}")
print("\nif z_2T or z_Q8 clears ~3-4 at a round where z_ham and z_node are <3 -> coarse nesting DETECTS across")
print("the cliff (a power win). if they all die together at ~R9 -> nesting confirms the data-processing bound: no reach.")

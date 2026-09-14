#!/usr/bin/env python3
# Round-by-round: does the LAG lens see structure at a round where HAMMING (and zero-lag byte-overlap) has
# gone blind? That would mean deeper reach, not just higher SNR. Report per round: z(hamming), z(byte=lag0),
# and the best NON-trivial lag (k not in {0,15}; k=15 is just -lag0 via the fold) with a Bonferroni-aware
# bar (|z|>~3.5 for 28 nontrivial lags). 1-bit NEIGHBOR vs INDEPENDENT null.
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
C=[int(x,16) for x in open(os.path.join(HERE,"rom_tick.hex")).read().split()]
Ck=[list(range(120))]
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
def ham(dA,dB): return sum(bin(x^y).count("1") for x,y in zip(dA,dB))/256.0
random.seed(19); N=6000
def se(xs): return statistics.pstdev(xs)/math.sqrt(len(xs))
def zof(a,b): return (statistics.mean(a)-statistics.mean(b))/math.sqrt(se(a)**2+se(b)**2)
print(f"LAG-vs-HAMMING round sweep (N={N}/cell). nontrivial lag = k not in {{0,15}}; Bonferroni bar ~|z|>3.5")
print(f"{'R':>3} {'z_ham':>7} {'z_byte(lag0)':>13} {'best_nontrivial_lag':>22} {'#|z|>3.5(nontriv)':>18}")
for R in [9,10,11,12,13,14]:
    hn=[];hi=[]; Ln=[[] for _ in range(30)]; Li=[[] for _ in range(30)]
    for _ in range(N):
        m=os.urandom(16); bit=random.randrange(len(m)*8)
        m2=bytes(mb^(1<<(bit%8)) if k==bit//8 else mb for k,mb in enumerate(m))
        dA=sha_rounds(m,R); dB=sha_rounds(m2,R); dX=sha_rounds(os.urandom(16),R); dY=sha_rounds(os.urandom(16),R)
        nA=nds(dA);nB=nds(dB);nX=nds(dX);nY=nds(dY)
        hn.append(ham(dA,dB)); hi.append(ham(dX,dY))
        for k in range(30):
            Ln[k].append(sum(dot(nA[i],Ck[k][nB[i]]) for i in range(32))/32.0)
            Li[k].append(sum(dot(nX[i],Ck[k][nY[i]]) for i in range(32))/32.0)
    zham=zof(hn,hi); zbyte=zof(Ln[0],Li[0])
    zk=[(abs(zof(Ln[k],Li[k])),k,zof(Ln[k],Li[k])) for k in range(30) if k not in (0,15)]
    zk.sort(reverse=True); nsig=sum(1 for a,_,_ in zk if a>3.5)
    print(f"{R:>3} {zham:>7.2f} {zbyte:>13.2f}     k={zk[0][1]:>2} z={zk[0][2]:>+7.2f}     {nsig:>10}")
print("\nDECISIVE: a round where |z_ham|<3 AND |z_byte|<3 (Hamming blind) but a nontrivial lag |z|>3.5")
print("-> the lag lens reaches DEEPER than bit-Hamming. If nontrivial lags die together with Hamming -> only sharper, not deeper.")

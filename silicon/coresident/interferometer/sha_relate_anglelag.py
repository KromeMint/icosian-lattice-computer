#!/usr/bin/env python3
# "angular across lag": per-position feature = the FULL 30-lag profile of that position's node-pair,
# dot(node_i(m), C^k[node_i(m')]) for k=0..29 (32 positions x 30 = 960-dim). The lag profile encodes the
# RELATIVE ROTATION between the two nodes -- the direction info the single cosine (k=0) discards. If that's
# the loss, which-bit accuracy climbs above the angular-only 48.5x @R4 toward the bit ceiling 128x.
import os,hashlib,random,math
HERE=os.path.dirname(os.path.abspath(__file__)); phi=(1+5**0.5)/2
U=[]
for line in open(os.path.join(HERE,'machine_init.hex')):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)) or 1.0; U.append([c/n for c in v])
def dot(i,j): return U[i][0]*U[j][0]+U[i][1]*U[j][1]+U[i][2]*U[j][2]+U[i][3]*U[j][3]
C=[int(x,16) for x in open(os.path.join(HERE,'rom_tick.hex')).read().split()]
Ck=[list(range(120))]
for k in range(1,30): Ck.append([C[Ck[k-1][n]] for n in range(120)])
K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]
H0=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];M=0xffffffff
def rr(x,n): return ((x>>n)|(x<<(32-n)))&M
def sha(msg,R):
    b=bytearray(msg);ml=len(b)*8;b.append(0x80)
    while len(b)%64!=56:b.append(0)
    b+=ml.to_bytes(8,'big');W=[int.from_bytes(b[i:i+4],'big') for i in range(0,64,4)]
    for i in range(16,64):
        s0=rr(W[i-15],7)^rr(W[i-15],18)^(W[i-15]>>3);s1=rr(W[i-2],17)^rr(W[i-2],19)^(W[i-2]>>10);W.append((W[i-16]+s0+W[i-7]+s1)&M)
    a,bb,c,d,e,f,g,h=H0
    for i in range(R):
        S1=rr(e,6)^rr(e,11)^rr(e,25);ch=(e&f)^((~e&M)&g);t1=(h+S1+ch+K[i]+W[i])&M
        S0=rr(a,2)^rr(a,13)^rr(a,22);mj=(a&bb)^(a&c)^(bb&c);t2=(S0+mj)&M
        h,g,f,e,d,c,bb,a=g,f,e,(d+t1)&M,c,bb,a,(t1+t2)&M
    return b''.join(((x+y)&M).to_bytes(4,'big') for x,y in zip(H0,[a,bb,c,d,e,f,g,h]))
assert sha(b'abc',64)==hashlib.sha256(b'abc').digest()
def flip(m,p): return bytes(mb^(1<<(p%8)) if k==p//8 else mb for k,mb in enumerate(m))
def feat(dA,dB):     # 960-dim: per position, the 30-lag profile
    out=[]
    for i in range(32):
        na=dA[i]%120; nb=dB[i]%120
        for k in range(30): out.append(dot(na,Ck[k][nb]))
    return out
D=960; NB=128; N_tr=300; N_te=2000
def run(R,seed):
    random.seed(seed)
    templ=[[0.0]*D for _ in range(NB)]
    for p in range(NB):
        for _ in range(N_tr):
            m=os.urandom(16); f=feat(sha(m,R),sha(flip(m,p),R))
            for j in range(D): templ[p][j]+=f[j]
        inv=1.0/N_tr; templ[p]=[x*inv for x in templ[p]]
    correct=0
    for _ in range(N_te):
        p=random.randrange(NB); m=os.urandom(16); f=feat(sha(m,R),sha(flip(m,p),R))
        best=1e18;bp=0
        for q in range(NB):
            tq=templ[q]; d=0.0
            for j in range(D):
                e=f[j]-tq[j]; d+=e*e
                if d>=best: break
            if d<best:best=d;bp=q
        if bp==p: correct+=1
    return correct/N_te
print('ANGULAR-ACROSS-LAG which-bit relater (per-position 30-lag profile, 960-dim). angular-only(k=0)=48.5x, bit=128x @R4.')
print(f"{'R':>3} {'acc':>8} {'x base':>7}")
for R in [4,6,64]:
    a=run(R,800+R); print(f'{R:>3} {100*a:>7.2f}% {a*NB:>6.1f}x')
print('climb above 48.5x => the lag/relative-rotation recovered the direction the cosine lost. R64 ~1x = no leak.')

import os, random, sys, time
A=os.path.join("..","silicon","coresident","analysis")
PHI=(1+5**0.5)/2
def gv(p): return p[0]+p[1]*PHI
verts=[]
for line in open(os.path.join(A,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
Q=[[(v[0],v[1]),(v[2],v[3]),(v[4],v[5]),(v[6],v[7])] for v in verts]
def ov(i,j): return round(sum(gv(Q[i][c])*gv(Q[j][c]) for c in range(4)),6)
nrm=ov(0,0)
ADJ={i:sorted(j for j in range(120) if j!=i and abs(ov(i,j)-nrm*0.809)<1e-3) for i in range(120)}
C=[int(v,16) for v in open(os.path.join("..","silicon","coresident","interferometer","rom_tick.hex")) if v.strip()]
seen,loops=[False]*120,[]
for s in range(120):
    if seen[s]: continue
    c=[s]; seen[s]=True; j=C[s]
    while j!=s: c.append(j); seen[j]=True; j=C[j]
    loops.append(c)
PH={n:p for cc in loops for p,n in enumerate(cc)}
SRC={i for i in range(120) if PH[i]%2==0}
UPD=[i for i in range(120) if i not in SRC]
SEAM=set([0,13,32,55,57,58,61,62,64,87,106,119])
XN={i:[j for j in ADJ[i] if j in SRC] for i in UPD}
PHIP=[(0,1)]
for _ in range(6):
    a,b=PHIP[-1]; PHIP.append((b,a+b))
def mixv(st,i,w):
    acc=0
    for k,j in enumerate(XN[i]):
        sg,e=w[k]; a,b=st[j]; fa,fb=PHIP[e]
        acc += sg*(a*fa if False else (lambda p,n: p)(a,0))*0 + sg*( (lambda: 0)() )
    return acc
def mul_phi(p,e):
    a,b=p
    for _ in range(e): a,b=b,a+b
    return (a,b)
def mix(st,i,w):
    acc=0
    for k,j in enumerate(XN[i]):
        sg,e=w[k]; acc += sg*mul_phi(st[j],e)[0]
    return acc
def fwd(st,Ws):
    s=st
    for W in Ws:
        t=[list(v) for v in s]
        for i in UPD: t[i][1]+=mix(s,i,W[i])
        t=[(a,a-b) if i in SEAM else (a,b) for i,(a,b) in enumerate([tuple(v) for v in t])]
        o=[None]*120
        for i in range(120): o[C[i]]=t[i]
        s=o
    return s
def invl(st,Ws):
    s=st
    for W in reversed(Ws):
        t=[s[C[i]] for i in range(120)]
        t=[(a,a-b) if i in SEAM else (a,b) for i,(a,b) in enumerate(t)]
        base=list(t); t=[list(v) for v in t]
        for i in UPD: t[i][1]-=mix(base,i,W[i])
        s=[tuple(v) for v in t]
    return s
rng=random.Random(77)
x=[(rng.randrange(-20,20),rng.randrange(-20,20)) for _ in range(120)]
tg=[(rng.randrange(-40,40),rng.randrange(-40,40)) for _ in range(120)]
D=int(sys.argv[1]); EP=int(sys.argv[2])
Ws=[{i:[(1,0)]*7 for i in UPD} for _ in range(D)]
def loss():
    y=fwd(x,Ws); return sum(abs(y[i][0]-tg[i][0])+abs(y[i][1]-tg[i][1]) for i in range(120))
L0=loss(); print(f"depth {D} signed · params {D*len(UPD)*7} · initial loss {L0:,}", flush=True)
t0=time.time()
for ep in range(EP):
    for d in range(D):
        for i in UPD:
            for k in range(7):
                cur=Ws[d][i][k]; best=cur; bl=loss()
                for sg in (1,-1):
                    for e in range(5):
                        if (sg,e)==cur: continue
                        Ws[d][i][k]=(sg,e); l=loss()
                        if l<bl: bl=l; best=(sg,e)
                Ws[d][i][k]=best
    print(f"  epoch {ep+1}: loss {loss():,}   ({time.time()-t0:.0f}s)", flush=True)
ok=sum(1 for i in range(120) if invl(fwd(x,Ws),Ws)[i]==x[i])
print(f"FINAL loss {loss():,} = {loss()/L0*100:.1f}% of initial · invertible {ok}/120 · multiplies 0")

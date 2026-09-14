#!/usr/bin/env python3
"""
Generate the CHIRAL ROMs: the carrier tick C=G5*q*G6 is the DIAGONAL of two independent commuting
actions -- LEFT  L(q)=G5*q  and  RIGHT R(q)=q*G6.  SO(4)=SU(2)_L x SU(2)_R, so left and right multiply
are separate degrees of freedom; the ordinary tick rides only the diagonal (one combined lag).

Emits:  rom_left.hex   L[n]  = node index of G5*Q[n]   (value at n moves to L[n] under a LEFT step)
        rom_right.hex  R[n]  = node index of Q[n]*G6   (value at n moves to R[n] under a RIGHT step)

Verifies (by construction, against the SAME G5,G6,C as gen_inverse_tick.py / rom_tick.hex):
  * R[L[n]] == L[R[n]] == C[n] == rom_tick[n]   -> the diagonal of the two chiral engines IS the tick,
                                                   and L,R commute (independent chiral dof).
  * period(L)=ord(G5), period(R)=ord(G6); the (left-lag,right-lag) torus has ordL*ordR cells vs the
    30 the diagonal tick reaches.
  * |{ q->g*q*h }| = 7200 two-sided transforms (=120^2/|{+-1}|) vs 120 one-sided.
"""
import math, os, sys
PHI=(1+5**0.5)/2; HERE=os.path.dirname(os.path.abspath(__file__))
def gm(A,B): a1,b1=A;a2,b2=B; return (a1*a2+b1*b2, a1*b2+b1*a2+b1*b2)
def ga(A,B): return (A[0]+B[0],A[1]+B[1])
def gs(A,B): return (A[0]-B[0],A[1]-B[1])
def gn(A): return (-A[0],-A[1])
def gv(A): return A[0]+A[1]*PHI
def qfl(L): return [(L[0],L[1]),(L[2],L[3]),(L[4],L[5]),(L[6],L[7])]
def qmul(a,b):
    (w1,x1,y1,z1)=a;(w2,x2,y2,z2)=b
    return [gs(gs(gs(gm(w1,w2),gm(x1,x2)),gm(y1,y2)),gm(z1,z2)),
            ga(ga(ga(gm(w1,x2),gm(x1,w2)),gm(y1,z2)),gn(gm(z1,y2))),
            ga(ga(gs(gm(w1,y2),gm(x1,z2)),gm(y1,w2)),gm(z1,x2)),
            ga(gs(ga(gm(w1,z2),gm(x1,y2)),gm(y1,x2)),gm(z1,w2))]
def fp(Q):
    v=[gv(c) for c in Q]; n=math.sqrt(sum(c*c for c in v)) or 1.0
    return tuple(round(c/n,6)+0.0 for c in v)
verts=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
Q=[qfl(L) for L in verts]; idx={fp(q):i for i,q in enumerate(Q)}; assert len(Q)==120
G5=[(0,-1),(-1,0),(1,-1),(0,0)]; G6=[(1,0),(0,-1),(0,0),(1,-1)]   # same as gen_inverse_tick.py

Lp=[idx[fp(qmul(G5,Q[i]))]     for i in range(120)]   # LEFT  step: q -> G5*q
Rp=[idx[fp(qmul(Q[i],G6))]     for i in range(120)]   # RIGHT step: q -> q*G6
C =[int(x,16) for x in open(os.path.join(HERE,"rom_tick.hex")).read().split()]  # the diagonal tick

# 1) diagonal == tick, and L,R commute
diag_RL=[Rp[Lp[n]] for n in range(120)]
diag_LR=[Lp[Rp[n]] for n in range(120)]
ok_diag = diag_RL==C and diag_LR==C
if not ok_diag:
    bad=[(n,C[n],diag_RL[n],diag_LR[n]) for n in range(120) if not(C[n]==diag_RL[n]==diag_LR[n])]
    print("FAILED: R.L / L.R does not equal rom_tick", bad[:8], file=sys.stderr); sys.exit(1)
print(f"diagonal check: R[L[n]] == L[R[n]] == rom_tick[n] for all 120 nodes  -> OK (L,R commute)")

# 2) periods (orders of the L,R permutations = orders of G5,G6)
def period(P):
    x=list(range(120));
    for k in range(1,200):
        x=[P[x[i]] for i in range(120)]
        if x==list(range(120)): return k
    return -1
ordL,ordR=period(Lp),period(Rp)
print(f"period(LEFT)=ord(G5)={ordL}   period(RIGHT)=ord(G6)={ordR}   diagonal tick period=30")
print(f"(left-lag,right-lag) torus cells = {ordL}*{ordR} = {ordL*ordR}  vs 30 the diagonal reaches")

# 3) two-sided transform count
twosided=set()
Mrow=[[None]*120 for _ in range(120)]  # M[g][x] = g*x  via left-perm of g
# left-perm of generator g applied to x: L_g[x] = idx(Q[g]*Q[x]); build once
Lg=[[idx[fp(qmul(Q[g],Q[x]))] for x in range(120)] for g in range(120)]
Rg=[[idx[fp(qmul(Q[x],Q[h]))] for x in range(120)] for h in range(120)]
for g in range(120):
    for h in range(120):
        twosided.add(tuple(Rg[h][Lg[g][x]] for x in range(120)))
print(f"two-sided transforms q->g*q*h : {len(twosided)}  (one-sided 120; 120^2/2 = 7200)")

with open(os.path.join(HERE,"rom_left.hex"),"w")  as f: f.write("\n".join(f"{v:02x}" for v in Lp)+"\n")
with open(os.path.join(HERE,"rom_right.hex"),"w") as f: f.write("\n".join(f"{v:02x}" for v in Rp)+"\n")
print(f"wrote rom_left.hex, rom_right.hex (120 entries each)")

# --- full LEFT/RIGHT multiply tables + inverse: the chiral_cpu picks ANY generator, reaching 7200 ---
ident=[i for i in range(120) if fp(Q[i])==(1.0,0.0,0.0,0.0)][0]
G5i=idx[fp(G5)]; G6i=idx[fp(G6)]
LM=[Lg[g][x] for g in range(120) for x in range(120)]   # LM[g*120+x] = g*x  (LEFT step by generator g)
RM=[Rg[h][x] for h in range(120) for x in range(120)]   # RM[h*120+x] = x*h  (RIGHT step by generator h)
inv=[[x for x in range(120) if Lg[g][x]==ident][0] for g in range(120)]   # g^-1 (computed from the group)
# cross-check inverse against the repo inv.hex IF present (inv.hex is gitignored; may be absent on a clean clone)
invp=os.path.join(HERE,"inv.hex")
if os.path.exists(invp):
    invrepo=[int(x,16) for x in open(invp).read().split()]
    assert inv==invrepo, "rom_inv disagrees with inv.hex"
    print("inverse cross-check vs inv.hex: OK")
# sanity: LEFT step by G5 == rom_left ; RIGHT step by G6 == rom_right ; default pair = tick
assert [LM[G5i*120+x] for x in range(120)]==Lp and [RM[G6i*120+x] for x in range(120)]==Rp
assert [RM[G6i*120+ LM[G5i*120+x] ] for x in range(120)]==C
# The tick's OWN generators give only the 30-cell diagonal (CRT: 5,6 coprime => every G5^a*q*G6^b = C^k).
# Chirality reaches NEW operations only with a LEFT generator OUTSIDE <G5>. Count & witness that.
diagorbit=set(); cur=tuple(range(120))
for _ in range(30):
    cur=tuple(C[cur[x]] for x in range(120)); diagorbit.add(cur)
subG5=set(); p=ident
for _ in range(ordL): p=LM[G5i*120+p]; subG5.add(p)     # <G5>
offcount=0; witness=None
for gL in range(120):                                    # slice: gR fixed = G6, sweep left generator
    op=tuple(RM[G6i*120+ LM[gL*120+x] ] for x in range(120))
    if op not in diagorbit:
        offcount+=1
        if witness is None: witness=gL
print(f"identity=node{ident}; G5=node{G5i}(ord {ordL},<G5>={sorted(subG5)}) G6=node{G6i}(ord {ordR})")
print(f"tick's own (G5^a,G6^b) all fold onto the 30-cell diagonal (CRT). LEFT-generator sweep (gR=G6):")
print(f"  {offcount}/120 left generators give an op OFF the diagonal orbit; e.g. gL=node{witness}.")
print(f"  -> chirality's new ops come from generators outside <G5>; full two-sided space = 7200.")
with open(os.path.join(HERE,"rom_leftmul.hex"),"w")  as f: f.write("\n".join(f"{v:02x}" for v in LM)+"\n")
with open(os.path.join(HERE,"rom_rightmul.hex"),"w") as f: f.write("\n".join(f"{v:02x}" for v in RM)+"\n")
with open(os.path.join(HERE,"rom_inv.hex"),"w")      as f: f.write("\n".join(f"{v:02x}" for v in inv)+"\n")
print(f"wrote rom_leftmul.hex, rom_rightmul.hex (14400 each), rom_inv.hex (120)  ident={ident} G5={G5i} G6={G6i}")

# --- CONJUGATION table: CJ[g*120+x] = g*x*g^-1 (the magnitude-preserving inner-automorphism sector = A5) ---
# CJ[g][x] = (g*x)*g^-1 = RM[g^-1][ LM[g][x] ].  The framework's distinguished chiral sector: fixes the real
# part (Born/norm invariant), and there are exactly |2I|/|center| = 60 of them (= A5, icosahedral rotations).
realp=lambda i: gv(Q[i][0])
CJ=[RM[inv[g]*120 + LM[g*120+x]] for g in range(120) for x in range(120)]
conjperms={tuple(CJ[g*120:(g+1)*120]) for g in range(120)}
fixes_real=all(abs(realp(CJ[g*120+x])-realp(x))<1e-9 for g in range(120) for x in range(120))
assert fixes_real, "conjugation must fix the real part on every node"
assert len(conjperms)==60, f"expected 60 distinct conjugations (A5), got {len(conjperms)}"
with open(os.path.join(HERE,"rom_conj.hex"),"w") as f: f.write("\n".join(f"{v:02x}" for v in CJ)+"\n")
print(f"wrote rom_conj.hex (14400): conjugation sector -- fixes real part={fixes_real}, distinct={len(conjperms)} (=A5, 60)")

# --- ANTIPODE q->-q : the cross-plate path (= the fold C^15), central & tick-stable ---
neg=[idx[fp([gn(c) for c in Q[i]])] for i in range(120)]
assert all(neg[neg[q]]==q for q in range(120)) and all(neg[q]!=q for q in range(120)), "antipode must be a fixed-point-free involution"
C15=list(range(120))
for _ in range(15): C15=[C[C15[i]] for i in range(120)]
assert C15==neg, "the fold C^15 must equal the antipode q->-q"
assert all(C[neg[q]]==neg[C[q]] for q in range(120)), "antipode must commute with the tick (central)"
with open(os.path.join(HERE,"rom_neg.hex"),"w") as f: f.write("\n".join(f"{v:02x}" for v in neg)+"\n")
print(f"wrote rom_neg.hex (120): antipode q->-q; fold C^15==antipode={C15==neg}, central & tick-stable (60 pairs)")

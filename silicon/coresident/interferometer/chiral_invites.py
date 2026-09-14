#!/usr/bin/env python3
# "What does the framework invite?" -- don't design a pairing, let the carrier show its own chiral structure.
# SO(4) = (SU(2)_L x SU(2)_R)/+-1 : every carrier motion is a DOUBLE ROTATION (an independent left angle and
# right angle). The tick C=G5*q*G6 rides the diagonal. Probe, exactly in Z[phi], what that structure invites:
#   A. FOLD is chiral: C^15 = -1. Decompose -- is the left factor home (G5^15=I) while the right is at its
#      half-turn (G6^15 = the central -1)? i.e. the fold = left-closure & right half-turn coincidence.
#   B. PHASE clock factors: the 30 tick-phases are a (left mod ord G5, right mod ord G6) CRT pair -- so the
#      temporal address is itself a LEFT clock x RIGHT clock, not one dial. Confirm the 30 are a bijection.
#   C. MAGNITUDE-preserving sector: which two-sided ops q->g*q*h fix the real part (the Born/norm invariant)?
#      Conjugations q->g*q*g^-1 (inner automorphisms). How many of the 7200 are they? (expect 60 = A5.)
import math, os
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
Q=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; Q.append(qfl(L))
idx={fp(q):i for i,q in enumerate(Q)}; assert len(Q)==120
G5=[(0,-1),(-1,0),(1,-1),(0,0)]; G6=[(1,0),(0,-1),(0,0),(1,-1)]
G5i=idx[fp(G5)]; G6i=idx[fp(G6)]; ident=idx[fp([(1,0),(0,0),(0,0),(0,0)])]
neg1=idx[fp([(-1,0),(0,0),(0,0),(0,0)])]
def realpart(i): return round(gv(Q[i][0]),6)     # scalar coordinate of node i
def power(gi,k):
    r=ident
    for _ in range(k): r=idx[fp(qmul(Q[r],Q[gi]))]
    return r

print(f"generators: G5=node{G5i} (real={realpart(G5i)}), G6=node{G6i} (real={realpart(G6i)}); ident=node{ident}, -1=node{neg1}")

# A. FOLD is chiral
L15=power(G5i,15); R15=power(G6i,15)
oL=next(k for k in range(1,61) if power(G5i,k)==ident); oR=next(k for k in range(1,61) if power(G6i,k)==ident)
print("\nA) FOLD  C^15 = G5^15 * q * G6^15")
print(f"   ord(G5)={oL}, ord(G6)={oR}.  G5^15 = node{L15} ({'IDENTITY -> LEFT closed' if L15==ident else '?'});"
      f"  G6^15 = node{R15} ({'-1 -> RIGHT half-turn' if R15==neg1 else '?'})")
print(f"   => the fold is where the LEFT holonomy has closed (15 = 3*ord5) and the RIGHT is at its half-turn")
print(f"      (15 mod 6 = 3 = ord6/2). The fold's -1 is delivered chirally, by the right factor.")

# B. PHASE clock factors (CRT)
phases=set((power(G5i,k), power(G6i,k)) for k in range(30))
print("\nB) PHASE  the 30 tick-phases as (left G5^k, right G6^k) pairs")
print(f"   distinct (left,right) pairs over k=0..29: {len(phases)}  -> {'bijection: the 30-clock IS a 5-clock x 6-clock (CRT)' if len(phases)==30 else 'NOT 30'}")

# C. MAGNITUDE-preserving sector: conjugations fix the real part
def conj(gi):  # q -> g q g^-1
    ginv=next(x for x in range(120) if idx[fp(qmul(Q[gi],Q[x]))]==ident)
    return tuple(idx[fp(qmul(qmul(Q[gi],Q[x]),Q[ginv]))] for x in range(120))
# does conjugation fix every node's real part?
gi_test=G5i
fixes_real=all(abs(realpart(conj(gi_test)[x])-realpart(x))<1e-6 for x in range(120))
conjs=set(conj(g) for g in range(120))
# how many of ALL 7200 two-sided ops preserve the real part on every node?
Lg=[[idx[fp(qmul(Q[g],Q[x]))] for x in range(120)] for g in range(120)]
Rg=[[idx[fp(qmul(Q[x],Q[h]))] for x in range(120)] for h in range(120)]
realpreserve=set()
for g in range(120):
    for h in range(120):
        op=tuple(Rg[h][Lg[g][x]] for x in range(120))
        if all(abs(realpart(op[x])-realpart(x))<1e-6 for x in range(120)): realpreserve.add(op)
print("\nC) MAGNITUDE sector  which two-sided ops fix the real part (the norm/Born invariant)?")
print(f"   conjugation q->g*q*g^-1 fixes every real part: {fixes_real}")
print(f"   distinct conjugations (inner automorphisms) = {len(conjs)}  (= |2I|/|center| = 60 = A5, icosahedral rotations)")
print(f"   two-sided ops (of 7200) that fix ALL real parts = {len(realpreserve)}  -> the magnitude-preserving sector")
print("\n=> INVITATION: left & right are not two banks -- they are the two chiralities of ONE double rotation.")
print("   The tick is their diagonal; the 30-phase clock is a LEFT(5) x RIGHT(6) product; the FOLD is the")
print("   left-closure/right-half-turn coincidence; and the norm-preserving motions are exactly the 60")
print("   conjugations (g,g^-1) = A5. Chirality invites a PARITY axis (left<->right) alongside the tick's")
print("   TIME axis (C vs C^-1) -- two counter-rotating carriers meeting at the fold.")

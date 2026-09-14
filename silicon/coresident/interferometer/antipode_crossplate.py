#!/usr/bin/env python3
# CO: "why wouldn't the transport use the antipodal cross-plate paths?"  Right -- I closed the plates for a
# clean linearity proof, but the framework already supplies a cross-plate path: the ANTIPODE q -> -q
# (= central -1). Probe, exact in Z[phi], what the antipodal path IS and whether transport should thread it:
#   1. -1 is the order-2 center; q->-q is fixed-point-free -> 60 antipodal pairs.
#   2. the FOLD is the antipode: C^15 = -1 as a permutation (q -> -q). So the fold already crosses antipodes.
#   3. it is STABLE under the tick: C(-q) = -C(q) (center commutes) -> an antipodal cross-link never re-routes.
#   4. quotient 2I/{+-1} = 60 = A5 -- the antipodal classes ARE the magnitude-preserving sector's index.
#   5. magnitude is antipode-BLIND: <-q,r> = -<q,r> so |<.>|^2 is identical -> antipodes are one Born cell.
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
neg=[idx[fp([gn(c) for c in Q[i]])] for i in range(120)]            # antipode q -> -q
C=[int(x,16) for x in open(os.path.join(HERE,"rom_tick.hex")).read().split()]

# 1. antipode structure
fpf=all(neg[q]!=q for q in range(120)); pairs={frozenset((q,neg[q])) for q in range(120)}
print(f"1. antipode q->-q: fixed-point-free={fpf}; antipodal pairs={len(pairs)} (expect 60); -1=node{neg[[i for i in range(120) if fp(Q[i])==(1.0,0,0,0)][0]]}")

# 2. fold = antipode
C15=list(range(120))
for _ in range(15): C15=[C[C15[i]] for i in range(120)]
print(f"2. C^15 == antipode (q->-q) as a permutation? {C15==neg}  -> the FOLD is the antipodal cross-map")

# 3. stable under tick: C . antipode == antipode . C
stable=all(C[neg[q]]==neg[C[q]] for q in range(120))
print(f"3. C(-q) = -C(q) (antipode central, cross-link never re-routes)? {stable}")

# 4. quotient 2I/{+-1}
classes={min(q,neg[q]) for q in range(120)}
print(f"4. antipodal classes 2I/{{+-1}} = {len(classes)}  (= A5 = 60 = the magnitude-preserving sector's index)")

# 5. magnitude antipode-blind: 4*Re<U_i,U_j> flips sign under i->-i, |.|^2 identical
def dot(i,j): return sum(gv(qmul([Q[i][0],gn(Q[i][1]),gn(Q[i][2]),gn(Q[i][3])][c] if False else Q[i][c], Q[j][c])) for c in range(4))
# simpler exact real overlap: Re(conj(a) b) = a0 b0 + a1 b1 + a2 b2 + a3 b3 (unit quaternions, real inner product)
def reovl(i,j): return round(sum(gv(Q[i][c])*gv(Q[j][c]) for c in range(4)),6)
blind=all(abs(abs(reovl(neg[q],r))-abs(reovl(q,r)))<1e-9 for q in range(0,120,7) for r in range(0,120,11))
signflip=all(abs(reovl(neg[q],r)+reovl(q,r))<1e-9 for q in range(0,120,7) for r in range(0,120,11))
print(f"5. <-q,r> = -<q,r> (sign flip)={signflip}; |<.,.>|^2 identical (antipode-blind Born cell)={blind}")

print("\n=> The transport SHOULD thread the antipode: it is a cross-plate path the framework already runs on")
print("   (the fold IS q->-q), it is stable under the tick (central), and it identifies the up/down pair as")
print("   ONE centrally-symmetric object -- 60 antipodal classes (= A5), each a single Born cell with a sign.")
print("   So an up/down pair is NOT 2x independent storage: it is 60 magnitude-cells x an antipodal (parity)")
print("   bit, cross-linked by the fold. My 'plate-closed, linear' mesh dropped exactly this coupling.")

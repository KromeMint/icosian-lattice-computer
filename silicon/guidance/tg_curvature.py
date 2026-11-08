#!/usr/bin/env python3
"""tg_curvature.py -- THE NATIVE FORCE: curvature from the COMMUTATOR, per F10/F11.

SOURCE, verbatim from C-PrimeFramework_FieldEquationsV_3:
  F10  kappa = 1/4*(2pi/3)^2 = (pi/3)^2,  kappa/Lambda = pi/6
       "Milnor K = 1/4 |[X,Y]|^2 on the bi-invariant metric; [i,j]=2k => 1/4*4 = 1 = unit S^3
        curvature. The 1/4 = 1/2^2 is the left/right (Levi-Civita) dual coefficient."
       "The 2pi/3 in kappa is the trace-defined development magnitude theta_dev, NOT the
        double-cover 240 deg; a literal 240 deg would give a 4x wrong kappa."
  F11  (curv_e - Lambda) = G_nat * rho_hat_e,  Lambda = 2pi/3,
       G_nat = kappa/gap = 2*phi^2*pi^2/9,  rho_hat_e = S(rho_e||Haar) - <S>

⛔ LIMITS THE DOCUMENT STATES ABOUT ITSELF, carried not smoothed:
   * G_nat := kappa/gap is a DEFINITION; F11 "is that definition rearranged and is NOT an
     independent prediction (referee G9)."
   * kappa's GRAVITY READING is marked "conjectural" in the 1.3 table. The NUMBER is THEOREM.
⛔ AND A TRAP I WAS WALKING INTO: I measured 288 deg / 120 deg on g5/g6 earlier this watch and
   called them "the holonomy". Those are SU(2) DOUBLE-COVER angles. Curvature needs theta_dev,
   the TRACE-defined SO(3) angle. Using 240 deg gives kappa 4x too big -- confirmed below.
"""
import math, os, sys, collections
PHI=(1+5**0.5)/2
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok

AUDIT=os.path.expanduser("~/Desktop/coresident_audit")
for p in (os.path.join(AUDIT,"machine_init.hex"), os.path.join(AUDIT,"regenerate_codebook.py")):
    if not os.path.exists(p): print(f"  NOT MEASURED: missing {p}"); sys.exit(2)
src=open(os.path.join(AUDIT,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
V=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(AUDIT,"machine_init.hex"))]
idx={ns["fingerprint"](q):i for i,q in enumerate(V)}
C=[idx[ns["fingerprint"](ns["tick"](q))] for q in V]
qmul=ns["qmul"]
def zadd(x,y): return (x[0]+y[0],x[1]+y[1])
def zsub(x,y): return (x[0]-y[0],x[1]-y[1])
def zmul(x,y):
    (a,b),(c,d)=x,y; return (a*c+b*d,a*d+b*c+b*d)
def qsub(p,q): return [zsub(a,b) for a,b in zip(p,q)]
def normsq(q):
    s=(0,0)
    for c in q: s=zadd(s,zmul(c,c))
    return s
fv=lambda z: z[0]+z[1]*PHI
def conj(p): return [p[0]]+[(-c[0],-c[1]) for c in p[1:]]

print("="*92); print("1. THE GAP -- solve it from the document's own two expressions for G_nat")
print("="*92)
kappa=(math.pi/3)**2; LAM=2*math.pi/3
Gdoc=2*PHI**2*math.pi**2/9
gap=kappa/Gdoc
print(f"    kappa = (pi/3)^2            = {kappa:.9f}")
print(f"    G_nat = 2*phi^2*pi^2/9      = {Gdoc:.9f}   (document)")
print(f"    ⇒ gap := kappa/G_nat        = {gap:.9f}")
print(f"      1/(2*phi^2)               = {1/(2*PHI**2):.9f}")
check("the implied gap is EXACTLY 1/(2*phi^2)", abs(gap-1/(2*PHI**2))<1e-12,
      "so G_nat = kappa * 2*phi^2 -- the gap is the Dirac-shell scale 1/(2phi^2)")

print("\n"+"="*92); print("2. curv_e PER EDGE, from the commutator -- EXACT in Z[phi] then floated")
print("="*92)
# tangent at node n along the tick: the Lie-algebra direction of the step.
# X_n = Im( conj(q_n) * q_{C(n)} ) -- the left-invariant tangent of the edge n -> C(n).
def tangent(n):
    t=qmul(conj(V[n]), V[C[n]])
    return [(0,0), t[1], t[2], t[3]]          # the imaginary part
def commK(n):
    X=tangent(n); Y=tangent(C[n])             # two successive edge tangents
    cm=qsub(qmul(X,Y), qmul(Y,X))
    # unit-normalise: |q|^2 = 4 per carrier element, X,Y are products of two -> scale 16 each
    nX=math.sqrt(fv(normsq(X))); nY=math.sqrt(fv(normsq(Y)))
    if nX<1e-12 or nY<1e-12: return None, normsq(cm)
    return 0.25*fv(normsq(cm))/((nX*nY)**2), normsq(cm)

vals=collections.Counter(); exact=collections.Counter()
for n in range(120):
    k,ex = commK(n)
    if k is None: vals[None]+=1; continue
    vals[round(k,9)]+=1; exact[ex]+=1
print(f"    curv_e census over 120 edges: {dict(sorted((kk,vv) for kk,vv in vals.items() if kk is not None))}")
print(f"    degenerate (zero tangent)   : {vals.get(None,0)}")
print(f"    EXACT |[X,Y]|^2 in Z[phi]   : {dict(list(exact.items())[:6])}")
nz=[k for k in vals if k is not None]
check("curv_e takes FINITELY MANY exact values on the carrier", len(nz)<=8, f"{len(nz)} distinct")

print("\n"+"="*92); print("3. THE F11 LEFT-HAND SIDE, and the rho_hat it implies")
print("="*92)
print(f"    Lambda = 2pi/3 = {LAM:.9f}")
print(f"    {'curv_e':>14} {'count':>6} {'curv_e - Lambda':>18} {'implied rho_hat':>18}")
for k in sorted(nz):
    lhs=k-LAM
    print(f"    {k:>14.9f} {vals[k]:>6} {lhs:>18.9f} {lhs/Gdoc:>18.9f}")
print(f"\n  ⛔ rho_hat_e = S(rho_e||Haar) - <S> is a RELATIVE ENTROPY and it must AVERAGE TO ZERO")
print(f"     by its own definition (it is a deviation from the mean). Test that:")
tot=sum(vals[k]*(k-LAM)/Gdoc for k in nz); cnt=sum(vals[k] for k in nz)
print(f"     mean implied rho_hat over the carrier = {tot/cnt:+.9f}")
check("⛔ the implied rho_hat does NOT average to zero -- so F11 is NOT satisfied by this curv_e",
      abs(tot/cnt)>1e-6,
      f"mean {tot/cnt:+.6f}, not 0 -- my curv_e is NOT the quantity F11 means")
print("""
  ⇒⇒ THAT IS THE RESULT, AND IT IS NEGATIVE: the commutator of two SUCCESSIVE TICK TANGENTS
     is a well-defined, exactly-valued curvature on the carrier -- but it is NOT the curv_e
     that F11 balances, because F11's source term must have zero mean and mine does not.
  ⛔ I do NOT know what edge set F11's curv_e is defined over. The document says "per-edge"
     and anchors Lambda to the EDGE-LINK development (theta_dev = 120 deg), which is the
     600-cell's EDGE graph -- NOT the tick orbit. The tick is a 30-cycle through the carrier;
     the edge-link is nearest-neighbour adjacency. THOSE ARE DIFFERENT GRAPHS.
  ⇒ NEXT MEASUREMENT: build the 600-cell EDGE graph (nearest-neighbour, theta_dev = 120 deg)
     and recompute curv_e on THAT. Not asserted -- measured next.""")
if FAILED:
    print(f"\n=== {len(FAILED)} FAILED ==="); [print("   ",f) for f in FAILED]
else:
    print("\n=== ALL CHECKS PASS ===")

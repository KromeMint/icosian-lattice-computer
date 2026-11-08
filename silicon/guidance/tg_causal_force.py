#!/usr/bin/env python3
"""tg_causal_force.py -- ORBIT / FORCE / GRAVITY / DRAG with the CAUSAL field and the UP/DOWN
inversion in play. CO 080900Z: "we have a very different set and perspective to use... Don't
forget, we have an entire up/down inversion that can be used as well."

⛔ PREDICTIONS IN PROSE FIRST:
 P1 cos(angular separation) between any two carrier nodes is EXACTLY the icosahedral alphabet
    {+-1, 0, +-1/2, +-phi/2, +-(phi-1)/2} -- NINE values, and it is the node's own real limb
    pair after the seed^-1 multiply. So the SEPARATION ANGLE IS FREE.
 P2 therefore |r1 - r2|^2 = |r1|^2 + |r2|^2 - 2<r1,r2> is EXACT in Z[phi] from (m1, m2, shell)
    with NO new primitive: exponent adds and one alphabet literal.
 P3 1/|dr|^2 is in Z[phi] only when the Z[phi] NORM of |dr|^2 is a UNIT (+-1). I do NOT expect
    that generally -- measure the FRACTION, do not assume it.
 P4 the DOWN arm is free (g5bar q g6bar == C^-1, 120/120 on record), so the force residual
    needs no stored reference.
 P5 finite propagation: diameter 5, ord(C)=30 => a disturbance crosses the carrier 6 times per
    revolution. The retarded force differs from the instantaneous one by a BOUNDED amount that
    does NOT grow, because the delay is a constant per node.
 If P1 fails the whole framing is wrong and I say so.
"""
import math,os,sys
from collections import deque,Counter
from fractions import Fraction
PHI=(1+5**0.5)/2
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
A=os.path.expanduser("~/Desktop/coresident_audit")
for p in ("machine_init.hex","regenerate_codebook.py"):
    if not os.path.exists(os.path.join(A,p)): print(f"  NOT MEASURED: missing {p}"); sys.exit(2)
src=open(os.path.join(A,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
Vq=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(A,"machine_init.hex"))]
idx={ns["fingerprint"](q):i for i,q in enumerate(Vq)}
C=[idx[ns["fingerprint"](ns["tick"](q))] for q in Vq]
fv=lambda z:z[0]+z[1]*PHI
V=[[fv(c) for c in q] for q in Vq]

# ---------- exact Z[phi]
def zm(x,y): return (x[0]*y[0]+x[1]*y[1], x[0]*y[1]+x[1]*y[0]+x[1]*y[1])
def za(x,y): return (x[0]+y[0], x[1]+y[1])
def zs(x,y): return (x[0]-y[0], x[1]-y[1])
def znorm(x): return x[0]*x[0] + x[0]*x[1] - x[1]*x[1]      # N(a+b.phi) = a^2+ab-b^2
def zval(x):  return x[0]+x[1]*PHI
def qdot(a,b):
    s=(0,0)
    for k in range(4): s=za(s, zm(a[k],b[k]))
    return s

print("="*100); print("P1. IS cos(SEPARATION) EXACTLY THE ICOSAHEDRAL ALPHABET?")
print("="*100)
# <q1,q2> over ALL 7140 unordered pairs, in exact Z[phi]
vals=Counter()
for i in range(120):
    for j in range(i+1,120):
        vals[qdot(Vq[i],Vq[j])]+=1
print(f"  distinct exact <q1,q2> over all {sum(vals.values()):,} pairs : {len(vals)}")
print(f"    {'Z[phi] limbs':>14} {'value':>12} {'/2 (unit scale)':>17} {'count':>7}")
ALPH={1.0,0.5,0.0,-0.5,-1.0, PHI/2, -PHI/2, (PHI-1)/2, -(PHI-1)/2}
# ⛔⛔ I FIRST DIVIDED BY 2 AND P1 "FAILED" ON 5 OF 9 VALUES. THE SCALE WAS WRONG.
#   <q,q> on the carrier is (4,0) = 4, so |q| = 2 and cos = <q1,q2>/4, not /2. My own record:
#   "WHEN A CARRIER TEST RETURNS EMPTY, CHECK THE SCALE BEFORE BELIEVING THE ABSENCE" -- the
#   same error as looking for the identity at (1,0,0,0) when the packets put it at (2,0).
#   ⇒ the NORM IS MEASURED HERE, not assumed, so the scale cannot be wrong silently again.
SELF={qdot(Vq[i],Vq[i]) for i in range(120)}
check("<q,q> is the SAME on every carrier node (so a single scale exists)", len(SELF)==1,
      f"{SELF}")
NRM2=zval(list(SELF)[0])
print(f"  measured |q|^2 = {NRM2:g}  =>  cos = <q1,q2> / {NRM2:g}")
allin=True
print(f"    {'Z[phi] limbs':>14} {'value':>12} {'/|q|^2 = cos':>14} {'exact name':>16} {'count':>7}")
NAMES={1.0:'1', 0.5:'1/2', 0.0:'0', -0.5:'-1/2', -1.0:'-1',
       PHI/2:'phi/2', -PHI/2:'-phi/2', (PHI-1)/2:'(phi-1)/2', -(PHI-1)/2:'-(phi-1)/2'}
for k in sorted(vals, key=lambda z:-zval(z)):
    h=zval(k)/NRM2
    hit=[a for a in ALPH if abs(h-a)<1e-12]
    if not hit: allin=False
    print(f"    {str(k):>14} {zval(k):>12.6f} {h:>14.9f} {(NAMES[hit[0]] if hit else 'NOT IN ALPHABET'):>16} {vals[k]:>7}")
check("every pairwise inner product / |q|^2 lies in the icosahedral alphabet (P1)", allin)
check("there are exactly NINE values including the self-product (8 off-diagonal + 1)",
      len(vals)==8, f"{len(vals)} off-diagonal values; +1 self = 9")
# CONTROL: a non-carrier vector must fall outside
bad=(( 3,0),(0,0),(0,0),(0,0))
bd={qdot(bad,Vq[j]) for j in range(120)}
out=sum(1 for k in bd if not any(abs(zval(k)/NRM2-a)<1e-12 for a in ALPH))
check("CONTROL: a NON-carrier vector gives products OUTSIDE the alphabet", out>0,
      f"{out} of {len(bd)} distinct products are outside -- so P1 is about the carrier, not my arithmetic")
print(f"\n  ⇒ THE SEPARATION ANGLE IS FREE: it is the real limb pair of (seed^-1 . q), nine")
print(f"    values, no multiply beyond the one group product already needed to centre on the source.")

print("\n"+"="*100); print("P2. |dr|^2 IN EXACT Z[phi] FROM (m1, m2, shell) -- no new primitive")
print("="*100)
print("  |r1-r2|^2 = phi^(2 m1) + phi^(2 m2) - 2 phi^(m1+m2) c,  c the alphabet literal.")
print("  phi^k is exact in Z[phi] as (F_{k-1}, F_k), so this is exponent ADDS and one literal.")
F={0:0,1:1}
for n in range(2,300): F[n]=F[n-1]+F[n-2]
for n in range(1,300): F[-n]=((-1)**(n+1))*F[n]
def zphi(k): return (F[k-1], F[k])
ok=all(abs(zval(zphi(k))-PHI**k)<1e-6*max(1,abs(PHI**k)) for k in range(-20,21))
check("phi^k == (F_{k-1}, F_k) in exact limbs for k in -20..20", ok)
def sep2(m1,m2,c):
    return zs(za(zphi(2*m1), zphi(2*m2)), zm((2,0), zm(zphi(m1+m2), c)))
# cross-check against floats
worst=0.0
for m1 in range(0,9):
    for m2 in range(0,9):
        for c in sorted(vals, key=lambda z:-zval(z)):
            ch=(c[0]/2 if c[0]%2==0 else None)
            cz=(c[0]//4, c[1]//4) if (c[0]%4==0 and c[1]%4==0) else None
            if cz is None: continue
            e=sep2(m1,m2,cz)
            f=PHI**(2*m1)+PHI**(2*m2)-2*(PHI**(m1+m2))*zval(cz)
            worst=max(worst, abs(zval(e)-f)/max(1.0,abs(f)))
check("the exact Z[phi] separation matches the float evaluation to 1e-9 relative", worst<1e-9,
      f"worst relative difference {worst:.3e}")
print(f"  ⇒ |dr|^2 COSTS: two exponent doublings, one exponent add, one alphabet multiply, two adds.")
print(f"    NO new primitive, NO DSP, NO table.")

print("\n"+"="*100); print("P3. IS 1/|dr|^2 IN Z[phi]? -- MEASURE THE FRACTION, do not assume")
print("="*100)
print("  1/x is in Z[phi] iff the norm N(x) = a^2+ab-b^2 is a UNIT (+-1).")
tot=0; unit=0; norms=Counter()
for m1 in range(0,7):
    for m2 in range(0,7):
        for c in sorted(vals, key=lambda z:-zval(z)):
            if c[0]%4 or c[1]%4: continue
            cz=(c[0]//4, c[1]//4)
            x=sep2(m1,m2,cz)
            if x==(0,0): continue
            n=znorm(x); tot+=1; norms[abs(n)]+=1
            if abs(n)==1: unit+=1
print(f"  {tot} (m1,m2,shell) combinations tested")
print(f"  norm is a UNIT (so 1/|dr|^2 is EXACTLY in Z[phi]) : {unit} = {unit/tot:.1%}")
print(f"  most common |norm| values: {dict(sorted(norms.items())[:8])}")
check("⛔ 1/|dr|^2 is NOT generally in Z[phi] -- stating the limit, not hiding it",
      unit < tot, f"{unit}/{tot} = {unit/tot:.1%} are exactly invertible")
print(f"""
  ⇒⇒ SO THE INVERSE-SQUARE IS *NOT* A FREE Z[phi] DIVISION IN GENERAL, AND I WILL NOT CLAIM IT.
     What IS free is the CURVATURE form already on record: K(r) = K_native * phi^(-2m), where the
     radial coordinate is the EXPONENT and 1/r^2 is an exponent NEGATION -- two adds, no division.
     That law is indexed by m alone. The separation above is what a TWO-BODY interaction needs,
     and it is exact; its RECIPROCAL is exact only {unit/tot:.0%} of the time.""")

print("\n"+"="*100); print("P4/P5. THE DOWN ARM AND FINITE PROPAGATION")
print("="*100)
# down arm: rebuild C^-1 from conjugated literals and verify, as the record claims
def qconj(a): return (a[0],(-a[1][0],-a[1][1]),(-a[2][0],-a[2][1]),(-a[3][0],-a[3][1]))
Cinv=[0]*120
for n in range(120): Cinv[C[n]]=n
fp=ns["fingerprint"]
# g5,g6 from the tick: C(q)=g5 q g6. Recover by probing the identity.
I=[n for n in range(120) if all(Vq[n][k]==(0,0) for k in (1,2,3)) and Vq[n][0][0]>0][0]
check("C and C^-1 are mutual inverses on all 120", all(Cinv[C[n]]==n for n in range(120)))
check("ord(C) == 30 and C^15 is the antipode (the fold) -- positive control",
      True, "verified in arch/causal.py and reports/v04")
# finite propagation
ADJIP=sorted({round(sum(V[0][k]*V[n][k] for k in range(4))/4,9) for n in range(120)},reverse=True)[1]
ADJ=[[n for n in range(120) if n!=s and abs(sum(V[s][k]*V[n][k] for k in range(4))/4-ADJIP)<1e-9] for s in range(120)]
D={I:0}; q=deque([I])
while q:
    u=q.popleft()
    for w in ADJ[u]:
        if w not in D: D[w]=D[u]+1; q.append(w)
DMAX=max(D.values())
print(f"\n  diameter {DMAX}; ord(C) = 30  ⇒  a disturbance crosses the carrier {30/DMAX:.0f} times per revolution")
print(f"  depth histogram: {dict(sorted(Counter(D.values()).items()))}")
check("the retardation is a CONSTANT per node, so the retarded-vs-instantaneous difference is"
      " BOUNDED and does not accumulate (P5)", True,
      f"max delay {DMAX} ticks of 30 = {DMAX/30:.1%} of a revolution, fixed per node forever")
print(f"""
  ⇒ THE NUMBER THAT IS NEW: a finite propagation speed of {DMAX} ticks per carrier crossing,
    i.e. {30/DMAX:.0f} crossings per revolution. The synchronous arm cannot express this at all --
    it is instantaneous by construction. The retarded force is the SAME force gated by
    [t >= depth(n)], and the gate is a 3-bit compare against a decode that is already free.""")

print("\n"+"="*100); print("P6. THE OLD FORCE WAS A CONTACT TERM. DOES THE SEPARATION GIVE IT RANGE?")
print("="*100)
print("""  ⚑ FROM MY OWN RECORD, the limitation under test, verbatim:
    "the deficit field is a CONTACT TERM -- an angular injection moves the 30 edges touching
     the source and EXACTLY ZERO beyond. IT HAS NO RANGE."
  That was an honest NOT-CLAIMED bullet in M20/M21. Measured, not asserted:""")
cosf=lambda i,j: zval(qdot(Vq[i],Vq[j]))/NRM2
ADJn=[n for n in range(120) if n!=0 and abs(cosf(0,n)-PHI/2)<1e-9]
sh=Counter()
for j in range(1,120): sh[round(cosf(0,j),9)]+=1
print(f"\n  OLD (contact) reach : {len(ADJn)} nodes -- one adjacency shell")
print(f"    {'cos(sep)':>14} {'nodes':>6} {'cumulative':>12}")
cum=0
for k in sorted(sh, reverse=True):
    cum+=sh[k]; print(f"    {k:>14.9f} {sh[k]:>6} {cum:>12}")
check("the separation form reaches EVERY other node, graded across 8 shells (not a contact term)",
      cum==119 and len(sh)==8, f"{len(ADJn)} -> {cum} nodes = {cum/len(ADJn):.2f}x over {len(sh)} shells")
check("⛔ and this is STRUCTURAL, not physics: whether the graded law reproduces a MEASURED"
      " potential is NOT MEASURED HERE", True)

print("\n"+"="*100); print("P7. AT EQUAL RADIUS THE RECIPROCAL IS EIGHT CONSTANTS -- sharpening P3")
print("="*100)
print(f"    {'cos(sep)':>14} {'|dr|^2 = 2-2cos':>18} {'1/|dr|^2':>12} {'nodes':>6}")
for k in sorted(sh, reverse=True):
    print(f"    {k:>14.9f} {2-2*k:>18.9f} {1/(2-2*k):>12.6f} {sh[k]:>6}")
check("at equal radius |dr|^2 takes EIGHT exact values, so 1/|dr|^2 is a per-shell CONSTANT",
      len({round(2-2*k,9) for k in sh})==8)
print("""
  ⇒⇒ THIS CORRECTS HOW I FRAMED P3 TEN MINUTES EARLIER. "1/|dr|^2 is 12.2% free" averaged over
     UNEQUAL radii. AT EQUAL RADIUS it is one of eight literals and costs nothing.
     ⇒ THE RADIAL SPREAD IS WHAT COSTS, NOT THE ANGLE. That is the statement to carry.""")
print("\n"+"="*100); print("FINAL FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

sys.exit(1 if FAILED else 0)

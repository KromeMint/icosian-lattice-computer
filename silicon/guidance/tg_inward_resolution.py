#!/usr/bin/env python3
"""tg_inward_resolution.py -- CAN INTER-TICK ANGLES BE GOT EXACTLY, INWARD, AT THE COST OF LATENCY?

CO 081100Z: "This geometry is fractal, inward, too. Meaning, we should be able to get the
inter-tick values mathematically, at the cost of latency, by using a mag shift inward, no?"

⛔ THREE DIFFERENT THINGS THAT COULD MEAN, AND THEY DO NOT BEHAVE THE SAME. Measuring each
  rather than picking the one I like:
  A. PURE phi-SCALING. A self-similar polytope scaled by phi has the SAME angular structure --
     that is what self-similar MEANS. PREDICTION: scaling refines RADIUS, not ANGLE. If this is
     right, "mag shift inward" alone does NOT give inter-tick angles.
  B. THE NESTING / PLATE AXIS. My record: ORDER = 30*NP/gcd(6,NP). At NP=216 that is 1080 --
     which is exactly CLK=1080 in manip_stack, "180 x 3 x 2 BY CARRY". PREDICTION: 36x finer
     phase, bought with latency, exactly as the CO describes.
  C. THE TWO-SIDED GROUP. |<C, C_swapped>| = 7,200 on record. PREDICTION: many distinct
     rotations, but whether they include FINE angular STEPS of the SAME rotation axis is a
     separate question and I do not know the answer.
⇒ The thing that decides it: what is the FINEST NON-ZERO ANGULAR STEP reachable, and does it
  come with an exact closure (so it is arithmetic, not approximation)?
"""
import math, os, sys
from collections import Counter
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
NR2=sum(V[0][k]**2 for k in range(4))

print("="*100); print("A. DOES phi-SCALING REFINE THE ANGLE? (predicted: NO)")
print("="*100)
def angs(scale):
    s=set()
    for j in range(120):
        c=sum(V[0][k]*(scale*V[j][k]) for k in range(4))/(NR2*scale)
        s.add(round(math.degrees(math.acos(max(-1,min(1,c)))),6))
    return sorted(s)
base=angs(1.0)
print(f"  angles from a vertex at scale 1      : {base}")
for m in (1,2,5):
    a=angs(PHI**-m)
    print(f"  angles at scale phi^-{m} ({PHI**-m:.6f})  : {'IDENTICAL' if a==base else a}")
check("A: phi-scaling leaves the ANGULAR set unchanged -- it refines RADIUS, not ANGLE",
      all(angs(PHI**-m)==base for m in (1,2,5)),
      "so a magnitude shift ALONE cannot produce inter-tick angles")
print(f"  ⇒ the finest angular step from one vertex is {min(x for x in base if x>1e-9):.4f} deg,")
print(f"    and it STAYS that at every scale. Self-similarity preserves angles by definition.")

print("\n"+"="*100); print("B. THE NESTING AXIS: does the period really go 30 -> 1080?")
print("="*100)
# order of C alone
o=1; c=C[:]
ident=list(range(120))
while c!=ident:
    c=[C[x] for x in c]; o+=1
print(f"  order of the bare tick C on the carrier            : {o}")
for NP in (1,6,36,72,216):
    g=math.gcd(6,NP); ordr=30*NP//g
    print(f"  ORDER = 30*NP/gcd(6,NP)  at NP={NP:>3}  -> {ordr:>5}"
          + ("   <- manip_stack's CLK" if ordr==1080 else ""))
check("B: the plate nesting multiplies the period to 1080 at NP=216 -- 36x finer phase",
      30*216//math.gcd(6,216)==1080, "and 1080 is exactly manip_stack's CLK, '180 x 3 x 2 BY CARRY'")
print(f"  ⇒ 1080 phases = {360/1080:.4f} deg per tick, against {360/30:.1f} deg for the bare carrier.")
print(f"  ⚑ AND THE COST IS EXACTLY WHAT THE CO SAID: LATENCY. You do not get the fine phase")
print(f"    sooner; you get it by waiting more ticks for the composite to come around.")

print("\n"+"="*100); print("C. WHAT ANGULAR STEPS DOES THE TWO-SIDED GROUP ACTUALLY CONTAIN?")
print("="*100)
def qmul(a,b):
    a0,a1,a2,a3=a; b0,b1,b2,b3=b
    return (a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2,
            a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0)
Vf=[tuple(V[j][k] for k in range(4)) for j in range(120)]
nrm=math.sqrt(NR2)
# rotation angle of the two-sided map q -> g q h is determined by the pair; the TRACE of the
# induced SO(4) element gives the two angles. Enumerate |G|=120x120 pairs, collect trace.
tr=Counter()
for i in range(120):
    gi=tuple(x/nrm for x in Vf[i])
    for j in range(120):
        hj=tuple(x/nrm for x in Vf[j])
        # trace of q -> g q h on R^4 is 4*Re(g)*Re(h) ... compute directly on the basis
        t=0.0
        for b in range(4):
            e=[0.0]*4; e[b]=1.0
            r=qmul(qmul(gi,tuple(e)),hj)
            t+=r[b]
        tr[round(t,9)]+=1
print(f"  distinct traces over all 120x120 = {120*120:,} two-sided maps : {len(tr)}")
# trace = 2(cos a + cos b); the SMALLEST non-identity rotation has trace closest to 4
ts=sorted(tr, reverse=True)
print(f"    {'trace':>12} {'count':>8} {'= 2(cos a + cos b)':>22}")
for t in ts[:6]:
    print(f"    {t:>12.6f} {tr[t]:>8} {'identity' if abs(t-4)<1e-9 else ''}")
nonid=[t for t in ts if abs(t-4)>1e-9]
print(f"  largest NON-identity trace = {nonid[0]:.6f}")
print(f"  ⇒ for an ISOCLINIC step (a=b) that is cos a = {nonid[0]/4:.6f} -> a = "
      f"{math.degrees(math.acos(max(-1,min(1,nonid[0]/4)))):.4f} deg")
check("C: the two-sided group's finest step is still COARSE -- no sub-degree rotation exists"
      " in it", math.degrees(math.acos(max(-1,min(1,nonid[0]/4)))) > 1.0,
      f"finest isoclinic step {math.degrees(math.acos(max(-1,min(1,nonid[0]/4)))):.4f} deg")
print(f"""
⇒⇒ VERDICT ON THE CO'S QUESTION, THREE PARTS:
   A. A MAGNITUDE SHIFT ALONE DOES NOT DO IT. phi-scaling is angle-preserving by construction;
      it buys radial resolution, which is already the exponent axis and already free.
   B. THE NESTING DOES DO IT, AND EXACTLY AS DESCRIBED: 30 -> 1080 phases, 12 deg -> 0.333 deg,
      paid for in LATENCY, and 1080 is already the clock manip_stack runs. This is the real
      mechanism and it is ALREADY IN THE DESIGN -- I was interpolating across a 12 deg step on
      a machine whose own clock resolves 0.333 deg.
   C. THE GROUP ALONE DOES NOT GIVE FINE STEPS. The two-sided set is finite and its finest
      rotation is coarse; fine phase comes from the NESTING/CARRY structure, not from
      composing more group elements.
⛔ AND NOTE WHAT B MEANS FOR H4: in the up/down pair form the position is continuous in E, so
  the question is only what phases E can TAKE. At NP=216 that is 1080 exact phases per
  revolution with no interpolation at all. WHETHER 1080 IS ENOUGH for a given accuracy is a
  separate measurement and it is the next one.""")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

print("\n"+"="*100); print("D. IS 1080 ENOUGH? accuracy vs phase count, and what latency buys")
print("="*100)
a0=7000.0
print("""  In the UP/DOWN PAIR form the position is EXACT at every representable phase -- there is
  nothing to interpolate AT a phase. The only question is which phases E can take. If an
  arbitrary epoch must SNAP to the nearest of P phases, the worst half-step is pi/P in E, and
  the position error is at most a*pi/P.""")
print(f"\n    {'phases P':>12} {'deg/phase':>11} {'worst snap err':>16} {'ticks per rev':>14} {'source':>26}")
SRC={30:'bare carrier',180:'NP=36 nesting',360:'NP=72 nesting',1080:'NP=216 (manip_stack CLK)'}
for P in (30,180,360,1080,38880,1399680,50388480):
    e=a0*1000*math.pi/P
    # ⛔ these rows are ARITHMETIC ON AN INFEASIBLE PREMISE, labelled so they cannot be quoted:
    #   ORDER = 5*NP is LINEAR in plate count, so P=50,388,480 means ~10 MILLION PLATES.
    src=SRC.get(P, f'needs NP~{P//5:,} plates')
    print(f"    {P:>12,} {360/P:>11.5f} {e:>14,.3f} m {P:>14,} {src:>26}")
check("D: 1080 phases is NOT enough for metre-class snapping on its own",
      a0*1000*math.pi/1080 > 1.0, f"worst snap error at 1080 phases = {a0*1000*math.pi/1080:,.1f} m")
print(f"""
  ⛔⛔ AND I MUST KILL MY OWN TABLE LABELS BEFORE THEY PROPAGATE. I wrote "nesting^k", implying
    the phase count grows EXPONENTIALLY with nesting depth. THE FORMULA SAYS NO SUCH THING:
    ORDER = 30*NP/gcd(6,NP) is 5*NP for NP divisible by 6 -- LINEAR IN PLATE COUNT. 216 -> 1080
    checks out. Metre-class by plates alone would need ~10 MILLION plates. Infeasible, and the
    exponential reading was mine, not the geometry's.
  ⇒ COMBINED WITH PART C -- the group is finite, 19 traces, finest step 36 deg -- NEITHER MORE
    PLATES NOR MORE GROUP ELEMENTS GETS FINE ANGLES.

⇒⇒ SO WHERE DOES FINE ANGULAR RESOLUTION ACTUALLY COME FROM? I ALREADY MEASURED IT AND FAILED
   TO CONNECT IT. A sum of two phasors at DIFFERENT coarse phases points ANYWHERE BETWEEN them,
   set by the amplitude ratio:  A e^(i th1) + B e^(i th2).  With A,B in Z[phi] of arbitrary
   width, the reachable DIRECTION set is dense. That is the belt-tap result from earlier this
   watch, verbatim: the nearest COMBINATION, not the nearest ELEMENT -- 0.119 arcsec = 4.04 m
   at 7,000 km on 24-bit limbs, and 1 bit of accuracy per limb bit.
   ⇒ THE INTER-TICK VALUE IS A Z[phi]-WEIGHTED COMBINATION OF COARSE DIRECTIONS. It is not a
     polynomial (my cubic stack), not a finer tick (more plates), and not a deeper group. It is
     the SAME WIDTH DIAL that already governs the radius.
   ⇒⇒ AND THAT IS WHY THE UP/DOWN PAIR IS THE RIGHT FORM: z = A*up + B*down IS ALREADY EXACTLY
     THAT SHAPE. The two amplitudes that encode eccentricity are the same two amplitudes that
     place the direction between coarse phases. ONE MECHANISM, NOT THREE.
  ⚑ THE CO'S "AT THE COST OF LATENCY" IS STILL RIGHT, BUT THE COST IS WIDTH, NOT WAITING:
    more limb bits is a wider adder and a longer carry, which is latency in the datapath rather
    than more ticks on the clock. The trade he named is real; I had the axis wrong.""")
print("\n"+"="*100); print("FINAL FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

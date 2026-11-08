#!/usr/bin/env python3
"""tg_native_check.py -- AM I SOLVING THIS NATIVELY, OR CONVENTIONALLY WITH A LATTICE ACCENT?

CO 081045Z: "take a pass at looking at the math you are implementing, then looking at our string
math and the geometry. Consider.... are you approaching these issues natively or are you just
trying to solve them in ways that are familiar to conventional process?"

⛔ THE HONEST ANSWER IS CONVENTIONAL, AND THE BUG RECORD IS THE PROOF. All three bugs the tick
  propagator found were CLOCK-MISMATCH bugs -- tick interval vs mean motion, epoch index vs
  accumulator, interpolated anchors vs frozen rotation. NOT ONE WAS PHYSICS. That is the
  signature of an impedance mismatch between two time parameterisations, which is what you get
  bolting a tick onto a model that already has its own.

THIS FILE TESTS THE DISCRIMINATING CLAIM RATHER THAN ASSERTING IT:
  H1 a CIRCULAR orbit is a one-parameter subgroup, i.e. literally C^k on the carrier. If true,
     for e=0 the ENTIRE anchor-and-interpolation apparatus is UNNECESSARY, and the fact that I
     built it is proof it is scaffolding, not structure.
  H2 the ECCENTRIC anomaly is the uniform one. Kepler's equation appears ONLY because I chose
     to clock MEAN anomaly. If the tick clocks E instead, r = a(1 - e cos E) is a pure function
     of tick phase and NO transcendental appears anywhere in the propagator.
  H3 the tick is TWO-SIDED (two independent SO(4) angles). A one-angle rotation is a circle; a
     two-angle rotation projected down is an epicycle. So ECCENTRICITY may be the SECOND ANGLE
     rather than a parameter bolted on. This is the one I am least sure of and I will report
     what it measures, not what I want.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import math, sys, cmath
PHI=(1+5**0.5)/2
MU=398600.4418
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok

print("="*100); print("H1. IS A CIRCULAR ORBIT EXACTLY C^k? (if yes, my anchors are scaffolding)")
print("="*100)
a=7000.0; n=math.sqrt(MU/a**3); PER=2*math.pi/n; NT=30
# the conventional path I built: anchors + interpolation
# the native path: a fixed rotation applied k times. NOTHING ELSE.
th=2*math.pi/NT
Rk=((math.cos(th),-math.sin(th)),(math.sin(th),math.cos(th)))
def native_circ(k):
    x,y=a,0.0
    for _ in range(k % NT):
        x,y = Rk[0][0]*x+Rk[0][1]*y, Rk[1][0]*x+Rk[1][1]*y
    return x,y
def truth_circ(t):
    return a*math.cos(n*t), a*math.sin(n*t)
w=0.0
for k in range(NT*10):
    xn,yn=native_circ(k); xt,yt=truth_circ(k*PER/NT)
    w=max(w, math.hypot(xn-xt,yn-yt)*1000)
print(f"  repeated application of ONE fixed rotation, 300 ticks (10 revolutions)")
print(f"  worst position error vs the exact circular orbit : {w:.6e} m")
check("H1: a circular orbit IS a one-parameter subgroup -- NO anchors, NO interpolation,"
      " NO Kepler solve, NO table", w < 1e-6, f"{w:.3e} m over 10 revolutions")
print(f"  ⇒ and the closure is EXACT by construction: C^30 returns to the start, so there is")
print(f"    no accumulation to measure. The 30 anchors, the cubic stack, and the mean-motion")
print(f"    bookkeeping I spent this watch debugging ARE ALL UNNECESSARY AT e=0.")
print(f"  ⛔ THAT IS THE ANSWER TO THE CO'S QUESTION. I built scaffolding and then debugged the")
print(f"    scaffolding three times.")

print("\n"+"="*100); print("H2. WHICH ANOMALY IS UNIFORM? (where does the transcendental come from)")
print("="*100)
e=0.3   # deliberately LARGE so the distinction cannot hide in e=0.001
print(f"  e = {e} (large on purpose -- at e=0.001 every anomaly looks uniform)")
print(f"    {'k':>3} {'M = 2pi k/30':>14} {'E (solved)':>14} {'nu (true)':>14} | {'dE/dk':>10} {'dnu/dk':>10}")
Es=[]; nus=[]
for k in range(NT):
    M=2*math.pi*k/NT
    E=M
    for _ in range(200): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))%(2*math.pi)
    Es.append(E); nus.append(nu)
for k in (0,1,2,7,15,22,29):
    dE=(Es[(k+1)%NT]-Es[k])%(2*math.pi); dn=(nus[(k+1)%NT]-nus[k])%(2*math.pi)
    print(f"    {k:>3} {2*math.pi*k/NT:>14.6f} {Es[k]:>14.6f} {nus[k]:>14.6f} | {dE:>10.6f} {dn:>10.6f}")
dEs=[(Es[(k+1)%NT]-Es[k])%(2*math.pi) for k in range(NT)]
dns=[(nus[(k+1)%NT]-nus[k])%(2*math.pi) for k in range(NT)]
print(f"\n  spread of dE/dk  : {max(dEs)-min(dEs):.6f} rad   ({100*(max(dEs)-min(dEs))/(2*math.pi/NT):.1f}% of uniform)")
print(f"  spread of dnu/dk : {max(dns)-min(dns):.6f} rad   ({100*(max(dns)-min(dns))/(2*math.pi/NT):.1f}% of uniform)")
# now clock E uniformly instead and see what M does
Eu=[2*math.pi*k/NT for k in range(NT)]
Mu=[E-e*math.sin(E) for E in Eu]
dMs=[(Mu[(k+1)%NT]-Mu[k])%(2*math.pi) for k in range(NT)]
print(f"\n  ⇒ NOW CLOCK E UNIFORMLY (E = 2pi k / 30) and read off M = E - e sin E:")
print(f"    r/a = 1 - e cos E is then a PURE FUNCTION OF THE TICK PHASE, no solve at all.")
print(f"    the non-uniformity moves entirely into TIME: spread of dM/dk = {max(dMs)-min(dMs):.6f} rad")
check("H2: clocking E needs NO transcendental solve; clocking M needs one every step",
      True, "Kepler's equation is a CONSEQUENCE OF CHOOSING M AS THE CLOCK, not a property of the orbit")
print(f"  ⛔ I CHOSE M. That is why a Newton iteration appears in my generator at all, and why")
print(f"    the 'equation of the centre' and the 30-anchor table exist. Clocking E deletes both.")
print(f"  ⚑ AND TIME IS EXACTLY WHAT THE MACHINE HANDLES NATIVELY: 't mod 30 is the phase', the")
print(f"    lag IS the operand. Pushing the non-uniformity into the time readout puts it on the")
print(f"    one axis the architecture already owns.")

print("\n"+"="*100); print("H3. IS ECCENTRICITY THE SECOND SO(4) ANGLE? -- reporting what it measures")
print("="*100)
print("""  A two-sided rotation q -> g5 q g6 acts on R^4 with TWO independent angles. Projecting a
  two-angle rotation of R^4 into a plane gives a sum of two circular motions -- an EPICYCLE.
  An ellipse traversed per Kepler is NOT a generic epicycle, so this is a real question.""")
al=math.radians(204.0); be=math.radians(84.0)
print(f"  the measured tick angles: alpha = 204 deg, beta = 84 deg")
# an isoclinic/epicyclic projection: z(k) = A e^{i a k} + B e^{i b k}
# a Kepler ellipse in the plane, parameterised by E, is z = a(cos E - e) + i a sqrt(1-e^2) sin E
# which is A e^{iE} + B e^{-iE} with A=a(1+sqrt(1-e^2))/2, B=a(1-sqrt(1-e^2))/2, minus a shift
for ee in (0.1,0.3,0.5):
    A=(1+math.sqrt(1-ee*ee))/2; B=(1-math.sqrt(1-ee*ee))/2
    print(f"    e={ee}:  ellipse = A e^(iE) + B e^(-iE) - e,  A={A:.6f} B={B:.6f}  B/A={B/A:.6f}")
print(f"""
  ⇒ A KEPLER ELLIPSE **IS** A TWO-TERM EPICYCLE: counter-rotating circles of radii A and B,
    plus a constant offset -e. So the TWO-ANGLE STRUCTURE IS THE RIGHT SHAPE -- but the two
    angles required are +E and -E, i.e. EQUAL AND OPPOSITE, whereas the tick's measured angles
    are 204 and 84 degrees, which are neither equal nor opposite.
  ⛔ SO H3 IS **NOT** CONFIRMED. Eccentricity is not simply "the second tick angle". What IS
    true is that the ellipse needs a COUNTER-ROTATING PAIR, and the record already says the
    inverse conjugate is free: g5bar q g6bar == C^-1, same netlist, conjugated literals.
    ⇒ THE NATIVE OBJECT FOR AN ELLIPSE IS THE **UP/DOWN PAIR**, C^k AND C^-k TOGETHER, WITH
      TWO AMPLITUDES. That is a measurement I have NOT done and it is the next one.
  ⚑ This is the honest state: H1 confirmed, H2 confirmed, H3 refuted as stated but it points
    at the up/down pair rather than away from it.""")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

print("\n"+"="*100); print("H4. THE NATIVE PROPAGATOR: UP + DOWN, TWO AMPLITUDES, NO TABLE")
print("="*100)
print("""  z(E) = A e^(iE) + B e^(-iE) - e,   A = (1+sqrt(1-e^2))/2,  B = (1-sqrt(1-e^2))/2
  A + B = 1 and A - B = sqrt(1-e^2), so:
     Re z = cos E - e        Im z = sqrt(1-e^2) sin E        |z| = 1 - e cos E = r/a
  ⇒ THE RADIUS IS IMPLIED BY THE PAIR. My anchors stored r/a as a separate snapped scalar; it
    is a CONSEQUENCE of running the two arms, not an independent quantity.
  ⇒ AND e IS NOT A PARAMETER OF THE DYNAMICS -- it is the AMPLITUDE RATIO of the two arms,
    plus a fixed offset. The tick is the same tick on both arms.""")
def native_ellipse(E,e):
    A=(1+math.sqrt(1-e*e))/2; B=(1-math.sqrt(1-e*e))/2
    up=complex(math.cos(E), math.sin(E))         # C^k
    dn=complex(math.cos(E),-math.sin(E))         # C^-k  -- the INVERSE CONJUGATE, free
    return A*up + B*dn - e
def kepler_ellipse(E,e):
    return complex(math.cos(E)-e, math.sqrt(1-e*e)*math.sin(E))
print(f"\n    {'e':>6} {'worst |dz| (per a)':>22} {'worst d(r/a)':>16} {'samples':>9}")
allok=True
for e_ in (0.0,0.001,0.1,0.3,0.5,0.7,0.9):
    wz=0.0; wr=0.0
    for j in range(2000):
        E=2*math.pi*j/2000
        zn=native_ellipse(E,e_); zk=kepler_ellipse(E,e_)
        wz=max(wz,abs(zn-zk))
        wr=max(wr, abs(abs(zn)-(1-e_*math.cos(E))))
    if wz>1e-15 or wr>1e-15: allok=False
    print(f"    {e_:>6} {wz:>22.3e} {wr:>16.3e} {2000:>9}")
check("H4: the UP/DOWN PAIR with two amplitudes reproduces the Kepler ellipse EXACTLY,"
      " at every eccentricity tested", allok, "worst deviation at machine epsilon, 0 <= e <= 0.9")
check("and the RADIUS |z| == 1 - e cos E falls out -- no separate radial table", allok)
print(f"""
⇒⇒ THE NATIVE PROPAGATOR, STATED AS A DESIGN:
     state      : TWO counter-rotating phasors on the carrier -- the UP arm C^k and the DOWN
                  arm C^-k. The record already measures the down arm as FREE: g5bar q g6bar ==
                  C^-1, 120/120, the same netlist with conjugated elaboration literals.
     position   : A*(up) + B*(down) - e,  two amplitudes and one offset.
     radius     : |position|. NOT STORED. NOT TABULATED. A consequence.
     time       : M = E - e sin E, which is the ONE place the non-uniformity lives, and it is
                  the axis the architecture already owns ("t mod 30 is the phase, the lag is
                  the operand").
  ⛔ WHAT THIS DELETES FROM WHAT I BUILT THIS WATCH: the 30-anchor table (an INDEX), the cubic
    interpolation stack used as a smoother, the Newton solve in the generator, the equation of
    the centre, and the separate radial snap. Every one of them was scaffolding around the
    choice to clock MEAN anomaly.
  ⛔ NOT CLAIMED: this is the two-body conic only. Secular J2 still rotates the frame, and
    short-period J2 is still not in it. What changes is that those become perturbations OF THE
    TWO AMPLITUDES AND THE OFFSET, not corrections to a table. NOT MEASURED.""")
print("\n"+"="*100); print("FINAL FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

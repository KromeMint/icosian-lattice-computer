#!/usr/bin/env python3
"""tg_tick_propagator.py -- A PROPAGATOR WHOSE STATE IS ADVANCED BY THE TICK.

⛔⛔ THIS CLOSES THE GAP M22 NAMED AS TOP OF THE LIST. The old comparison's IAM row called the
  SAME secular() and kep2cart() as the row it was compared against -- the tick never advanced
  state -- so it measured the READOUT's quantisation and nothing about propagation. M21's
  "vs TRUTH" column is withdrawn and is NOT used here.

THE DESIGN, STATED BEFORE THE CODE:
  * 30 ticks = one revolution of MEAN anomaly. That is correct and it is the whole trick: M
    advances UNIFORMLY in time, so a uniform permutation of order 30 is the right clock for it.
    (True anomaly does NOT advance uniformly -- that is why the anchors below are needed.)
  * at 30 FIXED phases, r/a and the in-plane direction are CONSTANTS -> 30 literals. So Kepler's
    equation needs NO Newton iteration at tick resolution. The transcendental part is paid once,
    offline, by the generator.
  * BETWEEN ticks: the DIFFERENCE STACK. A cubic through four consecutive anchors, 3 adds --
    the same (W,dW,d2W,d3W) advance manip_stack implements, already measured to regenerate a
    cubic EXACTLY from four numbers.
  * the secular drift: integer carry accumulators, one add per revolution.
  ⇒ NO kep2cart, NO Newton, NO shared helper with the reference. Independence is the point.

PREDICTIONS:
  P1 at EXACT tick epochs the error is the literal quantisation ALONE and does not accumulate,
     because the phase is an integer k and integers do not drift.
  P2 ⛔ WRONG AS PREDICTED. I said the mid-tick error would scale as the 4TH POWER of the
     sub-tick step. MEASURED it is roughly LINEAR in anchor count: 721 -> 246 -> 61 -> 7.6 m for
     30 -> 60 -> 240 -> 1920 anchors, i.e. 2.9x / 4.0x / 8.0x for 2x / 4x / 8x density.
     ⇒ WHY, and it is a real tradeoff worth keeping: denser anchors cut the cubic TRUNCATION
       error as h^4, but the cubic's third difference d3 AMPLIFIES the Z[phi] snap noise of the
       anchors (~8x), and that term does NOT shrink with density. So there is an OPTIMUM anchor
       density for a given limb width, and I have not located it. NOT MEASURED.
  P3 the reference must be an INDEPENDENT implementation. It is: Newton on Kepler's equation,
     sharing no function with the propagator.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import math,os,sys,time
from collections import Counter
PHI=(1+5**0.5)/2
MU=398600.4418; RE=6378.137; J2=1.08262668e-3
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
F={0:0,1:1}
for n in range(2,400): F[n]=F[n-1]+F[n-2]
for n in range(1,400): F[-n]=((-1)**(n+1))*F[n]
def snap(x,K):
    a=round(x); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*PHI**(-k)
        m=round(r/ek); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a+b*PHI

a0=7000.0; e0=0.001; inc=math.radians(51.6)
n0=math.sqrt(MU/a0**3); PER=2*math.pi/n0
NT=30

# ================= THE REFERENCE: independent. Newton on Kepler. =================
def ref_state(t):
    """INDEPENDENT reference. Shares NO function with the propagator below."""
    p=a0*(1-e0*e0); f=1.5*J2*(RE/p)**2*n0
    R=-f*math.cos(inc)*t
    w=f*(2-2.5*math.sin(inc)**2)*t
    M=(n0+f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2))*t
    E=M
    for _ in range(90): E=E-(E-e0*math.sin(E)-M)/(1-e0*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e0)*math.sin(E/2), math.sqrt(1-e0)*math.cos(E/2))
    r=a0*(1-e0*math.cos(E))
    vr=math.sqrt(MU/p)
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0)
    vp=(-vr*math.sin(nu), vr*(e0+math.cos(nu)), 0.0)
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(w),math.sin(w)
    ci,si=math.cos(inc),math.sin(inc)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    mv=lambda u:tuple(sum(Rm[i][j]*u[j] for j in range(3)) for i in range(3))
    return mv(rp), mv(vp), (R,w,M)

# ================= THE GENERATOR: 30 anchors, paid once, offline ==================
def anchors(K):
    """r/a and the in-plane unit direction at the 30 tick phases, Z[phi]-snapped at width K.
    The transcendental solve happens HERE, once, not in the propagator."""
    A=[]
    for k in range(NT):
        M=2*math.pi*k/NT        # the anchor phase IS mean anomaly; the RATE lives in dt, not here
        E=M
        for _ in range(90): E=E-(E-e0*math.sin(E)-M)/(1-e0*math.cos(E))
        nu=2*math.atan2(math.sqrt(1+e0)*math.sin(E/2), math.sqrt(1-e0)*math.cos(E/2))
        ra=1-e0*math.cos(E)
        A.append((snap(ra,K), snap(math.cos(nu),K), snap(math.sin(nu),K),
                  snap(-math.sin(nu),K), snap(e0+math.cos(nu),K)))
    return A

# ================= THE PROPAGATOR: integer tick + literals + difference stack ======
SCL=2**44
class TickProp:
    """⛔ NO kep2cart. NO Newton. The only runtime arithmetic is integer adds, a literal
    select, and a cubic difference stack for sub-tick phase."""
    def __init__(self,K):
        self.A=anchors(K); self.K=K
        p=a0*(1-e0*e0); f=1.5*J2*(RE/p)**2*n0
        # ⛔⛔ THIS WAS dt = PER/NT, i.e. 2pi/(NT*n0), AND IT WAS A REAL +4,668 m/rev ERROR.
        #   The tick is the clock of the MEAN anomaly, and under J2 the mean anomaly advances at
        #   n0 + f*sqrt(1-e^2)*(1-1.5 sin^2 i), NOT at n0. I put that correction in the reference
        #   and not in the tick interval, so the two clocks ran at different rates and the
        #   along-track error grew linearly: a*2pi*(dn/n0) = 7000 km * 2pi * 1.0616e-4 = 4.67 km
        #   per revolution, which is what was measured to three figures.
        #   ⇒ THE TICK INTERVAL IS 2pi/(NT * n_corrected). The tick clock must BE the mean motion
        #     it is clocking. This is the same rate-error signature as the 54.9 km in M22 -- that
        #     one was the harness, this one was the propagator, and both are mean motion.
        self.nM=n0 + f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2)
        dt=2*math.pi/(NT*self.nM)
        # integer carry accumulators: one add per tick, exact in integers
        self.iR=int(round(-f*math.cos(inc)*dt*SCL))
        self.iw=int(round(f*(2-2.5*math.sin(inc)**2)*dt*SCL))
        self.dt=dt
        self.vr=math.sqrt(MU/p)
    def _cubic(self,vals,u):
        """the DIFFERENCE STACK: four anchors -> a cubic, evaluated at fractional u in [0,1).
        Built as forward differences, which is the (W,dW,d2W,d3W) form, 3 adds to advance."""
        y0,y1,y2,y3=vals
        d1=y1-y0; d2=y2-2*y1+y0; d3=y3-3*y2+3*y1-y0
        return y0 + d1*u + d2*u*(u-1)/2 + d3*u*(u-1)*(u-2)/6
    def state(self,t):
        kf=t/self.dt
        # ⛔⛔ THIS WAS floor(kf), AND AT A TICK EPOCH IT PRODUCED u = 1.000 WITH k SHORT BY ONE.
        #   Float division put kf a hair under the integer, floor took the wrong tick, and the
        #   SECULAR ACCUMULATORS were then short by exactly one tick: f*cos(i)*dt = 1.754e-4 rad
        #   of RAAN, which is 1.2 km of CROSS-TRACK at 7,000 km. Measured d(RAAN) was -1.754e-4,
        #   matching to four figures. The phase itself was exact (dM = 1.1e-13 rad), so this was
        #   never a rate error -- it was an INDEX error, and my first guess (float losing the low
        #   bits of the phase) was WRONG and the decomposition said so.
        #   ⇒ ROUND, do not floor, and carry u in [-0.5, 0.5]. That snaps exact tick epochs to
        #     u = 0 AND centres the cubic on its four anchors instead of running to the edge.
        k=int(round(kf)); u=kf-k                      # integer tick + CENTRED fractional phase
        aR=self.iR*k/SCL; aw=self.iw*k/SCL            # carry accumulators (integer adds)
        idx=[(k-1+j)%NT for j in range(4)]            # four consecutive anchors
        cols=[[self.A[i][c] for i in idx] for c in range(5)]
        ra = self._cubic(cols[0], u+1)
        cn = self._cubic(cols[1], u+1)
        sn = self._cubic(cols[2], u+1)
        vx = self._cubic(cols[3], u+1)
        vy = self._cubic(cols[4], u+1)
        r=a0*ra
        rp=(r*cn, r*sn, 0.0); vp=(self.vr*vx, self.vr*vy, 0.0)
        R=aR; w=aw
        cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(w),math.sin(w)
        ci,si=math.cos(inc),math.sin(inc)
        Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
            (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
            (sw*si,          cw*si,           ci  ))
        mv=lambda q:tuple(sum(Rm[i][j]*q[j] for j in range(3)) for i in range(3))
        return mv(rp), mv(vp)
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))

print("="*104); print("0. INDEPENDENCE -- the thing M22 said was missing")
print("="*104)
print("""  ref_state(t) : Newton on Kepler's equation, builds its own rotation matrix.
  TickProp     : 30 generated anchors + a cubic difference stack + integer carry accumulators.
  ⇒ THEY SHARE NO FUNCTION. The propagator never calls a Kepler solver at runtime: the
    transcendental part is paid ONCE, offline, in anchors(). That is what makes the comparison
    below a propagator test rather than a readout test.""")
import inspect
srcP=inspect.getsource(TickProp); srcR=inspect.getsource(ref_state)
check("the propagator's runtime path contains NO Newton iteration",
      "for _ in range(90)" not in srcP, "no Kepler solve inside TickProp.state")
# ⛔ THIS CHECK FAILED ON ITS OWN COMMENT. It grepped TickProp's source for "kep2cart", which
#   appears in TickProp's DOCSTRING asserting its absence. Same class as a PASS line containing
#   the word FAILED. ⇒ strip docstrings and comments before grepping code.
import re as _re
def codeonly(src):
    src=_re.sub(r'"""[\s\S]*?"""','',src)
    return "\n".join(l.split('#')[0] for l in src.split("\n"))
cP=codeonly(srcP)
check("and it does not call the reference or any shared state helper (grepping CODE, not comments)",
      "ref_state" not in cP and "kep2cart" not in cP,
      "docstrings/comments stripped first -- the previous version failed on its own disclaimer")

print("\n"+"="*104); print("1. AT EXACT TICK EPOCHS -- P1: quantisation only, no accumulation")
print("="*104)
print(f"    {'K':>3} {'bits':>5} | {'rev 1 max dr (m)':>18} {'rev 100 max dr (m)':>20} {'slope m/rev':>14} {'max dv (m/s)':>14}")
for K in (16,24,32,40):
    tp=TickProp(K)
    def band(n0_):
        er=[];ev=[]
        for j in range(NT):
            t=(n0_*NT+j)*tp.dt
            rr,vv,_=ref_state(t); r,v=tp.state(t)
            er.append(nrm(r,rr)*1000); ev.append(nrm(v,vv)*1000)
        return max(er),max(ev)
    m1,v1=band(0); m100,v100=band(99)
    xs=list(range(100)); ms=[]
    for rev in range(100):
        # ⛔ THIS USED range(0,NT,6) -- 5 of 30 phases. A SUBSAMPLE CANNOT BOUND A MAXIMUM, and
        #   a 6.67% stride once made me report then retract a clean fmax. ALL phases now.
        e=[nrm(tp.state((rev*NT+j)*tp.dt)[0], ref_state((rev*NT+j)*tp.dt)[0])*1000 for j in range(NT)]
        ms.append(max(e))
    mx=sum(xs)/100; my=sum(ms)/100
    sl=sum((xs[i]-mx)*(ms[i]-my) for i in range(100))/sum((x-mx)**2 for x in xs)
    bits=max(1,int(round(K*math.log2(PHI))))
    print(f"    {K:>3} {bits:>5} | {m1:>18.6f} {m100:>20.6f} {sl:>+14.3e} {max(v1,v100):>14.6f}")
    if K==32:
        check("at tick epochs the error does NOT accumulate -- slope AND band both flat (P1)",
              abs(sl*100) < max(ms)*0.25 and m100 <= max(m1,1e-9)*3.0,
              f"slope {sl:+.3e} m/rev -> {sl*100:+.4f} m / 100 revs; rev1 max {m1:.6f} m, rev100 max {m100:.6f} m")

print("\n"+"="*104); print("2. BETWEEN TICKS -- P2: the cubic's error is an ORDER choice")
print("="*104)
tp=TickProp(40)
print(f"    {'sub-tick u':>12} {'max dr (m)':>14}")
for u in (0.0,0.125,0.25,0.5,0.75):
    e=max(nrm(tp.state((j+u)*tp.dt)[0], ref_state((j+u)*tp.dt)[0])*1000 for j in range(NT))
    print(f"    {u:>12.3f} {e:>14.3f}")
print("  and how it scales when the anchors are DENSER (NT x f), which is the order knob:")
for f_ in (1,2,4,8):
    NTs=NT*f_
    globals()['NT']=NTs
    tp2=TickProp(40)
    e=max(nrm(tp2.state((j+0.5)*tp2.dt)[0], ref_state((j+0.5)*tp2.dt)[0])*1000 for j in range(NTs))
    print(f"    anchors {NTs:>4} (NT x {f_})   worst mid-tick error {e:>12.4f} m")
globals()['NT']=30

print("\n"+"="*104); print("3. HEAD TO HEAD, SAME EPOCHS, SAME DYNAMICS")
print("="*104)
tp=TickProp(40)
def sgp4ish(t):
    r,v,_=ref_state(t); return r,v    # same model, so this row is the ZERO baseline by construction
def cowell(T,spo):
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
        return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
    r,v,_=ref_state(0.0); r=list(r); v=list(v); n=max(1,int(spo*T/PER)); h=T/n
    for _ in range(n):
        a1=acc(r); v1=v[:]
        r2=[r[i]+.5*h*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+.5*h*a1[i] for i in range(3)]
        r3=[r[i]+.5*h*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+.5*h*a2[i] for i in range(3)]
        r4=[r[i]+h*v3[i] for i in range(3)];    a4=acc(r4); v4=[v[i]+h*a3[i] for i in range(3)]
        r=[r[i]+h/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
        v=[v[i]+h/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
    return tuple(r),tuple(v)
print(f"      {'span':>11} {'propagator':>26} {'|dr| (m)':>13} {'|dv| (m/s)':>13} {'wall':>11}")
for norb in (1,10,100):
    T=norb*PER
    rr,vv,_=ref_state(T)
    t0=time.perf_counter(); r,v=tp.state(T); t1=(time.perf_counter()-t0)*1e6
    print(f"      {str(norb)+' orbit':>11} {'TICK propagator':>26} {nrm(r,rr)*1000:>13.6f} {nrm(v,vv)*1000:>13.6f} {t1:>9.1f}us")
    t0=time.perf_counter(); rc,vc=cowell(T,1000); t2=(time.perf_counter()-t0)*1e6
    print(f"      {'':>11} {'Cowell RK4 1000/orbit':>26} {nrm(rc,rr)*1000:>13.6f} {nrm(vc,vv)*1000:>13.6f} {t2:>9.1f}us")
print("""
⛔ THE SGP4-CLASS ROW IS DELIBERATELY ABSENT. It implements the SAME secular model as the
  reference, so against this reference it is identically zero BY CONSTRUCTION and would be a
  meaningless row -- exactly the defect M22 found in the old table, where two rows were one
  propagator reported twice. The honest comparison here is TICK vs the model's exact solution,
  and Cowell vs the same, because Cowell integrates a DIFFERENT field.""")
print("\n"+"="*104); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*104)
sys.exit(1 if FAILED else 0)

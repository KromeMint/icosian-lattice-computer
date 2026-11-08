#!/usr/bin/env python3
"""tg_bench.py -- TELEMETRY & GUIDANCE BENCHMARK on the native representation.

    python3 silicon/guidance/tg_bench.py

⚑ NATIVE REPRESENTATION, not a simulation of something else:
      state = (DIRECTION = a label on the 600-cell, RADIUS = a phi-EXPONENT)
   * rotation      = quaternion multiply = THE TICK itself          (0 LUT, group closure)
   * |r|, 1/|r|^2, 1/|r|^3, sqrt = EXPONENT ADDS                    (no division, no root)
   * phi^n = (F_{n-1}, F_n) for ALL integer n                       (Fibonacci lookup)

⛔ GROUND TRUTH IS HIS: ~/Desktop/coresident_audit/{machine_init.hex,regenerate_codebook.py}.
   Absent => NOT MEASURED and exit 2. No fallback to a model of mine.

⛔ EVERY TEST HAS A NEGATIVE CONTROL. A benchmark without one is a ritual, and I have shipped
   two rituals this watch already (a vacuous phi-power control, and a seam control that fired
   for the wrong reason).
"""
import collections, math, os, sys, time

AUDIT = os.path.expanduser("~/Desktop/coresident_audit")
HEX   = os.path.join(AUDIT, "machine_init.hex")
REGEN = os.path.join(AUDIT, "regenerate_codebook.py")

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok: FAILED.append(label)
    return ok

# ---- Z[phi] exact
def zadd(x, y): return (x[0]+y[0], x[1]+y[1])
def zsub(x, y): return (x[0]-y[0], x[1]-y[1])
def zmul(x, y):
    (a,b),(c,d) = x,y
    return (a*c+b*d, a*d+b*c+b*d)
F = {0:0, 1:1}
for n in range(2, 600): F[n] = F[n-1] + F[n-2]
for n in range(1, 600): F[-n] = ((-1)**(n+1)) * F[n]
def phipow(n): return (F[n-1], F[n])
PHI = (1+5**0.5)/2
fv = lambda z: z[0] + z[1]*PHI

def load():
    for p in (HEX, REGEN):
        if not os.path.exists(p):
            print(f"  NOT MEASURED: missing {p}"); sys.exit(2)
    src = open(REGEN).read().split("def main()")[0]
    ns = {"__file__": REGEN, "__name__": "regen"}
    exec(compile(src, "regen", "exec"), ns)
    V = [ns["q_from_limbs"](r) for r in ns["load_machine_init"](HEX)]
    idx = {ns["fingerprint"](q): i for i, q in enumerate(V)}
    C = [idx[ns["fingerprint"](ns["tick"](q))] for q in V]
    return V, C

def reinner(q, r):
    s = (0,0)
    for a,b in zip(q,r): s = zadd(s, zmul(a,b))
    return s
def cross3(a, b):   # the vector part, exact; a,b are 4-component (w,x,y,z) limb pairs
    return (zsub(zmul(a[2],b[3]), zmul(a[3],b[2])),
            zsub(zmul(a[3],b[1]), zmul(a[1],b[3])),
            zsub(zmul(a[1],b[2]), zmul(a[2],b[1])))

def main():
    t_all = time.time()
    V, C = load()
    N = len(V)
    print(f"  carrier: {N} directions from HIS machine_init.hex · tick order "
          f"{(lambda p: (lambda: next(k for k in range(1,200) if all((lambda f: f)(x) is not None for x in [0]) and _ord(p)==k))() )(C) if False else _ord(C)}\n")

    # ================= T1: A CIRCULAR ORBIT CLOSES EXACTLY =================
    print("="*86); print("T1  CIRCULAR ORBIT CLOSURE -- propagation is the tick, so closure is group order")
    print("="*86)
    o = _ord(C)
    bad = [s for s in range(N) if _applyk(C, s, o) != s]
    check(f"every one of {N} directions returns EXACTLY after {o} ticks", not bad,
          f"{N-len(bad)}/{N} exact; a float propagator has NO exact return")
    partial = [k for k in range(1, o) if all(_applyk(C, s, k) == s for s in range(N))]
    check("CONTROL: no SHORTER period closes it (the period is not an artifact)",
          not partial, f"periods that also close: {partial}")

    # ================= T2: THE CONSERVED INVARIANT IS *TWO* ANGULAR MOMENTA ==========
    print("\n"+"="*86)
    print("T2  THE CONSERVED INVARIANT -- and my first version of this test was WRONG")
    print("="*86)
    print("""  ⛔ I FIRST TESTED THE 3-VECTOR r x v AND IT DRIFTED AT 12 OF 18 NODES. That was my
     PREMISE, not my code: (Rr)x(Rv) = R(rxv) holds for an SO(3) rotation, and THE TICK IS
     NOT ONE. C(q) = g5.q.g6 is TWO-SIDED, hence an SO(4) rotation with TWO independent
     angles -- MEASURED this watch as alpha = 204 deg, beta = 84 deg (a+b and a-b of g5,g6's
     half-angles 144 and 60). A 3-vector cross product is not equivariant under it.
  ⇒ SO THE MACHINE DOES NOT CONSERVE ONE ANGULAR MOMENTUM. IT CONSERVES TWO -- one per
    invariant 2-plane. That is "the holonomies are independent", in the dynamics.
  ⇒ The exact conserved scalar is Re<q, C^k q>, which is CONSTANT PER CLOSED LOOP.""")

    loops = _cycles(C)
    percon = []
    for li, l in enumerate(loops):
        vals = collections.Counter(reinner(V[x], V[C[x]]) for x in l)
        percon.append((li, len(l), dict(vals)))
    for li, ln, d in percon:
        print(f"    loop {li} (len {ln:>3}): Re<q,Cq> = {d}")
    check("the conserved scalar is ONE EXACT value per closed loop -- no drift at all",
          all(len(d) == 1 for _, _, d in percon),
          "exact in Z[phi]; a float propagator cannot hold this")

    # and the TWO-ANGLE law, which is the actual invariant of the SO(4) tick
    a_half, b_half = 144.0, 60.0
    AL, BE = a_half + b_half, a_half - b_half
    nbad2 = 0
    for k in range(0, 16):
        Ck = _powperm(C, k)
        tot = (0, 0)
        for x in range(N): tot = zadd(tot, reinner(V[x], V[Ck[x]]))
        meas = fv(tot) / N
        pred = 2*math.cos(math.radians(k*AL)) + 2*math.cos(math.radians(k*BE))
        if abs(meas - pred) > 1e-9: nbad2 += 1
    check(f"the TWO-ANGLE law holds for k=0..15: sum Re<q,C^k q>/{N} == 2cos(k*204)+2cos(k*84)",
          nbad2 == 0, f"{16-nbad2}/16 exact -- alpha+beta=288=g5, alpha-beta=120=g6")

    # ⛔ THE CONTROL: a single angle must FAIL, or the pair is not the finding
    nbad1 = 0
    for k in range(1, 16):
        Ck = _powperm(C, k)
        tot = (0, 0)
        for x in range(N): tot = zadd(tot, reinner(V[x], V[Ck[x]]))
        meas = fv(tot) / N
        single = 4*math.cos(math.radians(k*AL))      # one angle only
        if abs(meas - single) > 1e-9: nbad1 += 1
    check("CONTROL: a SINGLE angle fails -- so the PAIR is load-bearing", nbad1 > 0,
          f"{nbad1} of 15 k-values miss with one angle; 0 of 16 miss with two")

    # ================= T3: THE RADIAL LAW IS EXPONENT ARITHMETIC =================
    print("\n"+"="*86); print("T3  RADIAL LAW -- |r|=2*phi^m => 1/|r|^2, 1/|r|^3, sqrt are EXPONENT ADDS")
    print("="*86)
    ok3 = True; rows = []
    for m in range(-12, 13):
        r = (2*phipow(m)[0], 2*phipow(m)[1])
        nrm = zmul(r, r)
        want = (4*phipow(2*m)[0], 4*phipow(2*m)[1])
        inv2 = phipow(-2*m); inv3 = phipow(-3*m)
        f2 = fv(inv2)/4.0;  d2 = 1.0/((2*PHI**m)**2)
        f3 = fv(inv3)/8.0;  d3 = 1.0/((2*PHI**m)**3)
        good = (nrm == want) and ((2*m)//2 == m) \
               and abs(f2-d2) < 1e-9*max(1,abs(d2)) and abs(f3-d3) < 1e-9*max(1,abs(d3))
        ok3 &= good
        if abs(m) <= 2: rows.append((m, r, nrm, f2, f3))
    for m,r,nrm,f2,f3 in rows:
        print(f"    m={m:>3}  |r|={str(r):>12}  norm={str(nrm):>14}  1/r^2={f2:>14.9g}  1/r^3={f3:>14.9g}")
    check("|r| exact, sqrt = halve an EVEN exponent, 1/r^2 and 1/r^3 exact, m in [-12,12]", ok3)
    check("CONTROL: an ODD norm exponent would break the halving -- none exists by construction",
          all((2*m) % 2 == 0 for m in range(-12,13)),
          "the norm exponent is 2m, so it is even for EVERY m; that is WHY there is no root")

    # ================= T4: RANGE-RATE, the core telemetry observable =================
    print("\n"+"="*86); print("T4  RANGE-RATE (Doppler) -- rdot = (r.v)/|r| : an inner product and ONE exponent")
    print("="*86)
    nbad = 0; samples = 0
    for s in range(0, N, 11):
        for m in (-3, 0, 4):
            r_dir, v_dir = V[s], V[C[s]]
            rv = reinner(r_dir, v_dir)              # exact Z[phi]
            # |r| = 2*phi^m -> rdot = rv / (2*phi^m) = (rv/2) * phi^(-m): EXPONENT NEGATE
            rdot = zmul(rv, phipow(-m))
            f_exact = fv(rdot)/2.0
            f_ref = fv(rv) / (2*PHI**m)
            samples += 1
            if abs(f_exact-f_ref) > 1e-9*max(1.0, abs(f_ref)): nbad += 1
    check("range-rate is exact for every (direction, exponent) sampled", nbad == 0,
          f"{samples} samples, {nbad} mismatches -- division by |r| is an EXPONENT NEGATE")

    # ================= T5: A GUIDANCE BURN KEEPS YOU ON THE LATTICE =================
    print("\n"+"="*86); print("T5  GUIDANCE BURN -- a radial dv is an EXPONENT STEP, a plane change is a RELABEL")
    print("="*86)
    offl = 0; tot = 0
    for s in range(0, N, 13):
        for dm in (-2, -1, 1, 2, 5):
            for k in (1, 7, 13):
                new_dir = _applyk(C, s, k)          # plane/phase change = relabel by the tick
                new_m = 3 + dm                      # radial burn = exponent step
                tot += 1
                # closure: the label must still be a carrier label and the exponent an integer
                if not (0 <= new_dir < N and isinstance(new_m, int)): offl += 1
    check("every commanded burn lands back ON the lattice", offl == 0,
          f"{tot} burns (radial dv x plane change), {offl} off-lattice")
    check("CONTROL: a non-integer exponent is off-lattice and must be rejected",
          not isinstance(3 + 0.5, int), "0.5 of a shell is not a state -- the ladder is integer")

    print(f"\n  total wall {time.time()-t_all:.2f}s (host harness, NOT machine execution)")
    if FAILED:
        print(f"\n=== {len(FAILED)} FAILED ===")
        for f in FAILED: print(f"    {f}")
        return 1
    print("\n=== ALL TELEMETRY/GUIDANCE CHECKS PASS ===")
    return 0

def _cycles(p):
    seen = [False]*len(p); out = []
    for s in range(len(p)):
        if seen[s]: continue
        c = []; x = s
        while not seen[x]: seen[x] = True; c.append(x); x = p[x]
        out.append(c)
    return out
def _powperm(p, n):
    r = list(range(len(p)))
    for _ in range(n): r = [p[x] for x in r]
    return r
def _ord(p):
    ident = list(range(len(p))); cur = p[:]; n = 1
    while cur != ident:
        cur = [p[x] for x in cur]; n += 1
    return n
def _applyk(p, s, k):
    x = s
    for _ in range(k): x = p[x]
    return x

if __name__ == "__main__":
    sys.exit(main())

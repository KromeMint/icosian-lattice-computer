#!/usr/bin/env python3
# Offboard tests from the EXACT carrier structure (no board). Two "how quantum is the algebra" numbers,
# each vs its value-definite/classical bound. Directions come from the 120 icosian vertices themselves
# (machine_init.hex) -- the carrier's own measurement axes, nothing imported.
import math, itertools
PHI=(1+5**0.5)/2
q=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI; x=L[2]+L[3]*PHI; y=L[4]+L[5]*PHI; z=L[6]+L[7]*PHI
        q.append((w,x,y,z))
# Bloch measurement axis = normalized vector (imaginary) part of each icosian; dedupe up to sign.
axes=[]
for (w,x,y,z) in q:
    n=math.sqrt(x*x+y*y+z*z)
    if n<1e-9: continue                       # +-1 elements: no axis
    v=(x/n,y/n,z/n); axes.append(v)
def key(v):
    v=v if (v[0],v[1],v[2])>=(-v[0],-v[1],-v[2]) else (-v[0],-v[1],-v[2])
    return tuple(round(c,6) for c in v)
uniq={}
for v in axes: uniq[key(v)]=v
A=list(uniq.values())
print(f"distinct icosian measurement axes: {len(A)}")
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]

# ---- #2 CHSH / Tsirelson ----  singlet correlation E(a,b) = -a.b ; classical bound 2, Tsirelson 2*sqrt2
# maximize |E(a0,b0)+E(a0,b1)+E(a1,b0)-E(a1,b1)| over axes drawn from the carrier's own directions.
best=0.0; arg=None
for a0,a1 in itertools.combinations(range(len(A)),2):
    for b0,b1 in itertools.combinations(range(len(A)),2):
        e00=-dot(A[a0],A[b0]); e01=-dot(A[a0],A[b1]); e10=-dot(A[a1],A[b0]); e11=-dot(A[a1],A[b1])
        for s in (e00+e01+e10-e11, e00+e01-e10+e11, e00-e01+e10+e11, -e00+e01+e10+e11):
            if abs(s)>best: best=abs(s); arg=(a0,a1,b0,b1)
print(f"\n[#2 CHSH]  classical/value-definite bound = 2.0")
print(f"           icosian-native max S = {best:.4f}   (Tsirelson ceiling = {2*math.sqrt(2):.4f})")
print(f"           -> {'EXCEEDS classical bound (nonlocal in the algebra)' if best>2+1e-6 else 'at/below classical bound'}"
      f"; reaches {100*best/(2*math.sqrt(2)):.1f}% of Tsirelson from the carrier's own axes.")

# ---- #5 Leggett-Garg (temporal) ----  qubit precessing under the tick; C(ti,tj)=cos(theta*(tj-ti)).
# tick angle on the qubit: C^15 = -1 (SU(2) rotation by 2*pi) => 15*theta = 2*pi => theta = 2*pi/15.
theta=2*math.pi/15
def C(dt): return math.cos(theta*dt)
# K3 = C(t1,t2)+C(t2,t3)-C(t1,t3); measure at integer TICK spacings; macrorealist bound |K3|<=1, quantum up to 1.5
bestK=-9; argK=None
for d1 in range(1,16):
    for d2 in range(1,16):
        K=C(d1)+C(d2)-C(d1+d2)
        if K>bestK: bestK=K; argK=(d1,d2)
print(f"\n[#5 Leggett-Garg]  macrorealist bound = 1.0")
print(f"           icosian-tick max K3 = {bestK:.4f}   (quantum ceiling = 1.5)  at tick spacings {argK}")
print(f"           -> {'VIOLATES macrorealism (temporal, in the algebra)' if bestK>1+1e-6 else 'satisfies macrorealism'}"
      f"; the tick drives the qubit past the classical temporal bound.")

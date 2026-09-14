#!/usr/bin/env python3
# The ON-DIE protocol, locked in a faithful model before silicon. Peres-Mermin square from Q8 (x) Q8.
# Two perm_cpu layers = 2 qubits. The MANIPULATION (inject) is measurement BACK-ACTION: measuring a
# Pauli that anticommutes with the current state updates it. Two modes:
#   A) BACK-ACTION ON  (inject updates the state each measurement)  -> expect chi = 6, and the SAME
#      observable gives context-DEPENDENT outcomes (row vs column). This is genuine contextuality,
#      realised by a classical stabilizer machine because measurement disturbs.
#   B) VALUE-DEFINITE CONTROL (no back-action: read fixed pre-assigned values) -> chi <= 4, and every
#      observable is context-INDEPENDENT. The control MUST land at 4; that is what makes an on-die 6
#      trustworthy.
import numpy as np, itertools, random
I2=np.eye(2,dtype=complex); X=np.array([[0,1],[1,0]],complex); Y=np.array([[0,-1j],[1j,0]],complex); Z=np.array([[1,0],[0,-1]],complex)
def kron(a,b): return np.kron(a,b)
sq=[[kron(X,I2),kron(I2,X),kron(X,X)],[kron(I2,Z),kron(Z,I2),kron(Z,Z)],[kron(X,Z),kron(Z,X),kron(Y,Y)]]
name=[["XI","IX","XX"],["IZ","ZI","ZZ"],["XZ","ZX","YY"]]
contexts=[("row0",[(0,0),(0,1),(0,2)]),("row1",[(1,0),(1,1),(1,2)]),("row2",[(2,0),(2,1),(2,2)]),
          ("col0",[(0,0),(1,0),(2,0)]),("col1",[(0,1),(1,1),(2,1)]),("col2",[(0,2),(1,2),(2,2)])]
eta={}
for lab,cells in contexts:
    P=np.eye(4,dtype=complex)
    for r,c in cells: P=P@sq[r][c]
    eta[lab]=int(round(P[0,0].real))
def measure(psi,P):                       # projective +-1 measurement WITH back-action (collapse)
    Pp=(np.eye(4)+P)/2; pr=float(np.vdot(psi,Pp@psi).real)
    if random.random()<pr: o=+1; proj=Pp
    else: o=-1; proj=(np.eye(4)-P)/2
    v=proj@psi; n=np.linalg.norm(v)
    return o, (v/n if n>1e-9 else psi)
def rand_state():
    v=np.random.randn(4)+1j*np.random.randn(4); return v/np.linalg.norm(v)

random.seed(1); np.random.seed(1)
# ---- MODE A: back-action ON. Per context, from a fresh copy of the shot's state, measure the 3 in
#      sequence (they commute -> product is deterministic = eta). chi = mean over shots of sum eta_c*prod.
SH=4000; chiA=0.0
xx_in_row=[]; xx_in_col=[]      # context-dependence probe on observable XX (row0 vs col2)
for _ in range(SH):
    psi0=rand_state(); s=0.0
    for lab,cells in contexts:
        psi=psi0.copy(); prod=1
        for r,c in cells:
            o,psi=measure(psi,sq[r][c]); prod*=o
            if lab=="row0" and (r,c)==(0,2): xx_in_row.append(o)
            if lab=="col2" and (r,c)==(0,2): xx_in_col.append(o)
        s+=eta[lab]*prod
    chiA+=s
chiA/=SH
# ---- MODE B: value-definite control. Fix one +-1 value per observable (best noncontextual assignment).
best=-99
for a in itertools.product([1,-1],repeat=9):
    v={(r,c):a[3*r+c] for r in range(3) for c in range(3)}
    s=sum(eta[lab]*np.prod([v[cell] for cell in cells]) for lab,cells in contexts)
    best=max(best,s)

print("=== ON-DIE PROTOCOL (modelled) — Peres-Mermin from Q8, two layers ===")
print(f"context signs eta: {eta}")
print(f"\n[MODE A  back-action ON  (inject = collapse/update)]  chi = {chiA:.3f}   (target 6)")
# context-dependence: XX measured in row0 vs col2 -- distributions must be reproducible only if value-dep
import statistics
print(f"   context-dependence probe: XX outcome mean  in-row0={statistics.mean(xx_in_row):+.3f}  "
      f"in-col2={statistics.mean(xx_in_col):+.3f}  (both ~0 = XX has NO fixed value; it is context-set)")
print(f"\n[MODE B  value-definite CONTROL (no back-action)]     chi_max = {best}   (bound 4)")
print(f"\nSEPARATION = {chiA - best:.3f}.  On silicon: inject-with-update must reproduce MODE A (~6) while")
print(f"the no-update control reproduces MODE B (=4). Trust an on-die 6 ONLY if the control reads 4.")

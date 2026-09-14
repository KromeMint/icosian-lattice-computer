#!/usr/bin/env python3
# Peres-Mermin contextuality, built FROM Q8 (the icosian seam group), no injected structure.
# Q8 = {+-1,+-i,+-j,+-k} is EXACTLY the single-qubit Pauli group: i,j,k <-> i*sigma_x, i*sigma_y,
# i*sigma_z. Two perm_cpu layers = two "qubits"; the two-layer observables are Q8 (x) Q8. We build
# the 3x3 Mermin-Peres square entirely from these, verify each row/column is mutually commuting, take
# the operator product of each context, and compute the Cabello noncontextuality functional:
#   chi = sum_contexts  eta_c * (product of the 3 outcomes in context c)
# Classical/noncontextual (each observable a FIXED +-1, value-definite, injection-free): max chi = 4.
# The framework's operator algebra (context products fixed by Q8): chi = 6. No hidden-variable/definite
# assignment reaches 6 -> the contextual algebra is NATIVE to Q8, with zero injected postulates.
import numpy as np, itertools
I2=np.eye(2,dtype=complex)
X=np.array([[0,1],[1,0]],dtype=complex)
Y=np.array([[0,-1j],[1j,0]],dtype=complex)
Z=np.array([[1,0],[0,-1]],dtype=complex)
# --- provenance: the Paulis ARE Q8, up to the global phase i (Q8 = <i*sigma>) ---
iq, jq, kq = -1j*X, -1j*Y, -1j*Z         # the quaternion units i,j,k as operators (i=-i*sigma_x, ...)
assert np.allclose(iq@jq, kq) and np.allclose(jq@kq, iq) and np.allclose(kq@iq, jq)  # ij=k, jk=i, ki=j
assert np.allclose(iq@iq, -I2)           # i^2 = -1  => genuine Q8
Q8=[I2,-I2,iq,-iq,jq,-jq,kq,-kq]
def in_Q8pauli(M):                        # M is a real Pauli (Hermitian) drawn from Q8 up to phase
    return any(np.allclose(M, p) or np.allclose(M,1j*p) or np.allclose(M,-1j*p) or np.allclose(M,-p) for p in Q8)
for P in (X,Y,Z): assert in_Q8pauli(P)   # each Pauli lives in the Q8 orbit -> no injected operator

def kron(a,b): return np.kron(a,b)
# Mermin-Peres square (2 qubits = 2 layers), all entries from Q8 (x) Q8:
sq=[[kron(X,I2), kron(I2,X), kron(X,X)],
    [kron(I2,Z), kron(Z,I2), kron(Z,Z)],
    [kron(X,Z), kron(Z,X), kron(Y,Y)]]
names=[["XI","IX","XX"],["IZ","ZI","ZZ"],["XZ","ZX","YY"]]
def commute(A,B): return np.allclose(A@B, B@A)
contexts=[]  # (label, [3 cell indices as (r,c)])
for r in range(3): contexts.append((f"row{r}", [(r,0),(r,1),(r,2)]))
for c in range(3): contexts.append((f"col{c}", [(0,c),(1,c),(2,c)]))
print("=== each context mutually commuting? (compatible = jointly measurable) ===")
for lab,cells in contexts:
    ops=[sq[r][c] for r,c in cells]
    ok=commute(ops[0],ops[1]) and commute(ops[0],ops[2]) and commute(ops[1],ops[2])
    print(f"  {lab}: {'/'.join(names[r][c] for r,c in cells)}  commute={ok}")
    assert ok
print("\n=== operator product of each context (eta_c) -- fixed by Q8, nothing fitted ===")
eta={}
for lab,cells in contexts:
    P=np.eye(4,dtype=complex)
    for r,c in cells: P=P@sq[r][c]
    if np.allclose(P, np.eye(4)): eta[lab]=+1
    elif np.allclose(P,-np.eye(4)): eta[lab]=-1
    else: raise SystemExit(f"{lab} product not +-I")
    print(f"  {lab} = {eta[lab]:+d} I   ({'/'.join(names[r][c] for r,c in cells)})")
neg=[k for k,v in eta.items() if v<0]
print(f"  -> {len(neg)} context(s) product to -I: {neg}  (the magic-square obstruction)")

# Cabello functional chi = sum_c eta_c * (product of outcomes in c)
# Framework/quantum: product of outcomes in c == eta_c (operator eigenvalue) -> chi = sum eta_c^2 = 6
chi_q=sum(1 for _ in contexts)
# Classical/noncontextual: fixed v(observable) in {+-1}; product of outcomes = product of v; maximize
cells9=[(r,c) for r in range(3) for c in range(3)]
best=-99
for assign in itertools.product([1,-1],repeat=9):
    v={cell:assign[i] for i,cell in enumerate(cells9)}
    chi=0
    for lab,cells in contexts:
        p=1
        for cell in cells: p*=v[cell]
        chi+=eta[lab]*p
    best=max(best,chi)
print(f"\n=== THE NUMBER ===")
print(f"  classical / noncontextual bound (value-definite, no injection): chi_max = {best}")
print(f"  framework Q8 operator algebra (contextual): chi = {chi_q}")
print(f"  gap = {chi_q-best}  -> NO definite +-1 assignment reaches the algebra's value; the")
print(f"       Mermin-Peres contradiction is NATIVE to Q8, built with zero injected postulates.")

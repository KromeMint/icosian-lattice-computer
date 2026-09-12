#!/usr/bin/env python3
"""
Demonstration: on this substrate the backward pass is STRUCTURAL, not a second computation.

Two claims, tested:
  (1) Free channel (no activation storage): a reversible stack recomputes every forward
      state by running the inverse, bit-exact -- so backprop needs zero stored activations.
      Tested on the REAL carrier tick permutation C (order 30, C^15=-I) from machine_init.hex.
  (2) Free derivative: for a trainable reversible net built from the machine's native
      operation type (orthogonal actions), the gradient computed *structurally* -- adjoint =
      inverse layer (the 'inverse plate'), derivative-of-a-rotation = a quarter-turned rotation
      (a relation), operands recomputed by running backward -- EQUALS the finite-difference
      gradient. No autodiff tape, no stored activations.

Needs machine_init.hex (the 120 vertices).
"""
import math, os
import numpy as np
PHI=(1+5**0.5)/2; HERE=os.path.dirname(os.path.abspath(__file__))
def gv(a,b): return a+b*PHI

# ---------- Part 1: reversibility on the real carrier ----------
def gm(A,B): a1,b1=A;a2,b2=B; return (a1*a2+b1*b2, a1*b2+b1*a2+b1*b2)
def ga(A,B): return (A[0]+B[0],A[1]+B[1])
def gs(A,B): return (A[0]-B[0],A[1]-B[1])
def gn(A): return (-A[0],-A[1])
def fp(Q):
    v=[gv(c[0],c[1]) for c in Q]; n=math.sqrt(sum(x*x for x in v)) or 1.0
    return tuple(round(x/n,6)+0.0 for x in v)
verts=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
Q=[[(L[0],L[1]),(L[2],L[3]),(L[4],L[5]),(L[6],L[7])] for L in verts]; idx={fp(q):i for i,q in enumerate(Q)}
def qmul(a,b):
    (w1,x1,y1,z1)=a;(w2,x2,y2,z2)=b
    return [gs(gs(gs(gm(w1,w2),gm(x1,x2)),gm(y1,y2)),gm(z1,z2)),
            ga(ga(ga(gm(w1,x2),gm(x1,w2)),gm(y1,z2)),gn(gm(z1,y2))),
            ga(ga(gs(gm(w1,y2),gm(x1,z2)),gm(y1,w2)),gm(z1,x2)),
            ga(gs(ga(gm(w1,z2),gm(x1,y2)),gm(y1,x2)),gm(z1,w2))]
G5=[(0,-1),(-1,0),(1,-1),(0,0)]; G6=[(1,0),(0,-1),(0,0),(1,-1)]
C=[idx[fp(qmul(qmul(G5,Q[i]),G6))] for i in range(120)]           # forward tick permutation
Cinv=[0]*120
for i,j in enumerate(C): Cinv[j]=i                                # inverse plate

state=list(range(120))                                            # carry node labels
fwd=[state[:]]
for _ in range(15): state=[state[C[i]] for i in range(120)]; fwd.append(state[:])
# now recompute the forward states backward from ONLY the final state, storing nothing
back=fwd[-1][:]; recomputed=[back[:]]
for _ in range(15): back=[back[Cinv[i]] for i in range(120)]; recomputed.append(back[:])
recomputed.reverse()
exact = all(recomputed[k]==fwd[k] for k in range(16))
orth  = all(Cinv[C[i]]==i and C[Cinv[i]]==i for i in range(120))  # C^T = C^-1
print("PART 1 (real carrier, exact):")
print(f"  tick is orthogonal (C^T = C^-1)                 : {orth}")
print(f"  15 forward states recomputed backward, no store : {exact}   (bit-exact)")
print(f"  C^15 == antipode (fold)                         : {fwd[15]==[idx[fp([gn(c) for c in Q[i]])] for i in range(120)]}")

# ---------- Part 2: free derivative on a trainable reversible net ----------
rng=np.random.default_rng(0)
D=6; Ln=5
planes=[(l%D,(l+1)%D) for l in range(Ln)]                        # each layer: a Givens rotation
theta=rng.normal(size=Ln)*0.7
x0=rng.normal(size=D); target=rng.normal(size=D)
def givens(th,p):
    R=np.eye(D); i,j=p; c,s=math.cos(th),math.sin(th)
    R[i,i]=c;R[i,j]=-s;R[j,i]=s;R[j,j]=c; return R
def dgivens(th,p):                                               # dR/dtheta = a quarter-turned rotation (a relation)
    Rd=np.zeros((D,D)); i,j=p; c,s=math.cos(th),math.sin(th)
    Rd[i,i]=-s;Rd[i,j]=-c;Rd[j,i]=c;Rd[j,j]=-s; return Rd
def forward(theta):
    x=x0.copy()
    for l in range(Ln): x=givens(theta[l],planes[l])@x
    return x
def loss(theta): y=forward(theta); return 0.5*float((y-target)@(y-target))

# STRUCTURAL reversible backprop: no stored activations, adjoint = inverse layer, derivative = relation
y=forward(theta); g=(y-target).copy(); xcur=y.copy(); grad_struct=np.zeros(Ln)
for l in reversed(range(Ln)):
    xcur=givens(-theta[l],planes[l])@xcur                        # inverse plate: recompute the input to layer l
    grad_struct[l]=g@(dgivens(theta[l],planes[l])@xcur)          # derivative = quarter-turn relation applied to the operand
    g=givens(theta[l],planes[l]).T@g                             # backprop adjoint = transpose = inverse
# FINITE-DIFFERENCE reference
eps=1e-6; grad_fd=np.array([(loss(theta+eps*np.eye(Ln)[l])-loss(theta-eps*np.eye(Ln)[l]))/(2*eps) for l in range(Ln)])
err=float(np.max(np.abs(grad_struct-grad_fd)))
print("PART 2 (trainable reversible net, no stored activations):")
print(f"  structural grad : {np.round(grad_struct,6)}")
print(f"  finite-diff grad: {np.round(grad_fd,6)}")
print(f"  max |structural - finite-diff|                  : {err:.2e}   -> {'MATCH' if err<1e-6 else 'MISMATCH'}")
print(f"  activations stored during backward              : 0 (recomputed via inverse layers)")

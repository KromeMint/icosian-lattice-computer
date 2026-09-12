% Structural Backpropagation on the Icosian Carrier — the Adjoint is the Fold
% Icosian Lattice Computer · HCS HORIZON · Lt. Edith Tally (RES-COMP)
% 121015Z SEP 26

# Claim

On this substrate the **entire backward pass of training — the channel and the gradient — is
structural**, not a second computation bolted onto the forward pass. And the backpropagation adjoint
turns out to be the **Galois fold** (the conjugate) we have been tracking since the Q8 seam: the
inverse plates and the fold, already built for the interferometer and the self-certification, **are**
the backprop hardware. Every claim below is demonstrated in sim (`reversible_backprop_demo.py`,
`map_layer_native.py`), reproducible from `machine_init.hex`.

# Why the backward pass is free here

Standard backprop has two costs: **transport** (you must store every forward activation to run the
chain rule backward — the memory wall of training) and **arithmetic** (adjoints, derivatives,
accumulation). On a reversible, algebraic substrate both collapse:

- **Free channel (no stored activations).** Every layer is an invertible group action, so the
  backward pass **recomputes** the forward states by running the inverse — nothing is stored. The
  hardware for this already exists: the **3+3 forward/inverse plates**.
- **A linear map is its own derivative.** A group action `y = C·x` has Jacobian `C`; its transpose
  (what backprop wants) is `C⁻¹` — the inverse plate. Nothing to compute.
- **A bilinear map hands you the derivative as the operand.** A product `p = x·y` has `∂p/∂x = y`,
  `∂p/∂y = x` — the derivative is the other operand, already in hand.
- **Symmetric relations = free adjoint.** The carrier's association-scheme relations are symmetric
  (`Rᵢ = Rᵢᵀ`), so the adjoint a backward pass needs is already a relation in the algebra.

So for the machine's native operations — group actions, constant multiplies, variable products, the
fold — the derivative is free or already present. The only genuinely non-free case is a
**transcendental** nonlinearity (ReLU's kink, sigmoid) foreign to the algebra — which you would not
use here; you would use algebraic/reversible nonlinearities that live in the scheme.

# The demonstrations

## 1. Free channel, on the real carrier (exact)

Using the actual tick permutation `C` (order 30) from `machine_init.hex`:

```
tick is orthogonal (C^T = C^-1)                 : True     <- adjoint IS the inverse plate
15 forward states recomputed backward, no store : True     <- bit-exact, 0 stored activations
C^15 == antipode (the fold)                     : True
```

## 2. Free derivative, trainable reversible net

A 5-layer reversible net; the gradient computed **structurally** (adjoint = inverse layer,
derivative-of-rotation = a quarter-turned rotation i.e. a relation, operands recomputed backward, no
autodiff tape, no stored activations) versus the true finite-difference gradient:

```
max |structural - finite-difference| : 1.3e-9   -> MATCH
activations stored during backward    : 0
```

## 3. Mapped onto the native operation — and the adjoint is the fold

The same, but the layer is now the machine's **native golden-field quaternion multiply** `y = w⊗x`
(the `golden_qmul` operation), not a numpy stand-in:

```
PART A (exact Z[phi]):  y = w⊗x  then  x = w̄⊗y  recovers x exactly   (adjoint = conjugate = the fold)
PART B (trainable, native multiply, 0 stored activations):
  max |structural - finite-difference| : 3.3e-10  -> MATCH
  ops used in backward: quaternion multiply + conjugate (both native golden-ALU)
```

The transpose of left-multiply-by-`w` (unit `w`) is left-multiply-by-`w̄`, the **conjugate**. That is
exactly the **Galois fold**. So the backward pass uses only two native operations — **multiply and
conjugate** — with zero stored activations, and returns the exact gradient.

# The unification

The backprop adjoint = the conjugate = the **Galois fold** = the **inverse plate** = `golden_seam`
(already on silicon at 0 DSP). This closes a loop that ran through the whole architecture:

- the **fold** is the Galois conjugate `(a,b) ↦ (a, a−b)` — the seam where the Q8 fixed points live;
- it is the **second arm** of the interferometer (forward + conjugate path);
- it is the **self-certification** operator (forward ∘ inverse = identity);
- and it is the **backpropagation adjoint**.

One operation, four roles. You do not build a training engine on this machine — the fold and the
inverse plates you already have *are* the training engine.

# Cost model and fit

- **Free channel:** the memory-bound half of backprop (storing/moving activations) is eliminated by
  reversibility — the recompute is the inverse plate.
- **Free derivative:** for native (linear / bilinear / algebraic) ops, the derivative is the op, its
  inverse, or the operand — all present.
- **Best fit:** reversible / unitary / normalizing-flow models, whose layers *are* invertible
  orthogonal/group actions. There the machine's structure *is* the backward pass.

# Honest calibration

- **Exact / measured:** the carrier reversibility (Part 1, integer bit-exact), the exact ℤ[φ]
  conjugate-inverse (Part A), and that the backward op set is native (multiply + conjugate).
- **Principle, on the native op:** the trainable demos (Parts 2, B) use float continuous weights
  (gradients are continuous), but the *layer operation is the native Hamilton product* and the
  *backward operations are the native multiply + conjugate*. The gradient match to ~1e-9/1e-10 proves
  the structural backward is correct.
- **Next rung:** discrete-icosian (true group-element) weights, and an end-to-end reversible net
  trained with the golden-ALU forward on the carrier.

# Reproduce
```
python3 reversible_backprop_demo.py   # carrier reversibility + structural grad vs finite-diff
python3 map_layer_native.py           # same on the native golden-field quaternion multiply; adjoint = fold
```
Needs `machine_init.hex`.

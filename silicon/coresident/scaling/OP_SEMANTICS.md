% What Our "Op" Is — and Why It Is Not a Linear-Algebra Op
% Reading the 4,320 GOPS Honestly
% Icosian Lattice Computer · HCS HORIZON · Lt. Edith Tally (RES-COMP)
% 130145Z SEP 26

# The claim, and the trap

The doubled complex measures **4,320 GOPS** (144 plates × 120 nodes × 250 MHz). It is tempting to
compare that to a GPU's "TOPS" — and that comparison is **wrong in both directions**, because a GPU's
op and our op are *not the same kind of operation*. This note defines each precisely so the 4,320 GOPS
can be read for what it actually is.

# The linear-algebra op (what GPUs/TPUs count)

The unit that TOPS and FLOPS count is the **MAC — multiply-accumulate**: `a·b + c`, on scalar numbers
(fp32, fp16, int8). A matrix multiply is N³ MACs; a neural-net layer is a matrix-vector product, i.e.
MACs. Properties of a MAC:

- **Arithmetic on scalars** — a real multiply plus an add.
- **Costs a multiplier** — a DSP block or a systolic processing element, and the energy to switch it.
- **Approximate** — floating point rounds; int8 quantises. Error accumulates.
- **Irreversible** — from `a·b + c` you cannot recover `a, b, c`. Information is destroyed; by
  Landauer that erasure has a thermodynamic floor.
- **Uncertified** — a wrong MAC produces a wrong number with no built-in flag.

# Our op (the group-action / holonomic transport)

Our unit is **one application of the tick to one carrier node**:
```
q  ->  C(q) = g5 · q · g6
```
a **group action** — a rotation/permutation of one node on the 120-icosian carrier. Properties:

- **Algebraic/geometric, not scalar arithmetic** — it applies a *group element*, not a multiply-add.
- **Costs a wire.** Because g5, g6 are fixed unit icosians (components 0/±1), the "multiply" folds to
  select-and-negate — it is realised as **routing, 0 DSP.** No multiplier switches.
- **Exact** — the arithmetic is exact ℤ[φ] (golden-field integers). No rounding, ever.
- **Reversible** — C is invertible (C⁻¹ = C²⁹, C³⁰ = I). The op carries its own inverse; nothing is
  erased. This is a different *logical class* than a MAC.
- **Self-certified** — the value lands on the node the permutation routes to (WHERE = WHAT); a
  companion engine checks it. A wrong op is *flagged*, not silent.

So a MAC and our op are different objects: one destroys information to approximate a scalar product;
the other transports a state exactly and reversibly, for the price of a wire.

# What one of our ops "contains" (the honest equivalence)

One node-op `q -> g5·q·g6` is a **full exact quaternion group multiplication in ℤ[φ]**. If you did that
same work in the linear-algebra opset:

- a quaternion Hamilton product ≈ 16 real multiplies + ~12 adds;
- the tick is **two** quaternion products (g5·q, then ·g6) + a norm ≈ ~32 real multiplies + adds;
- each "real" number is a golden-field pair `(a,b)`, so each real multiply is itself a golden-field
  multiply ≈ 4 integer multiplies + 3 adds.

That totals **~150 exact integer multiply-adds per node-op** — which our machine **does not perform.**
It obtains the result **structurally, by routing**, because multiplying by a unit icosian *is* a
permutation-plus-sign. So:

> Each of our ops delivers the result of **~150 exact mul-adds** at the cost of **one wire (0 DSP).**

Turned into the linear-algebra unit for scale intuition:
**4,320 GOPS × ~150 ≈ ~650,000 GOPS ≈ ~650 TOPS-equivalent of *exact* integer arithmetic** — the work
the op replaces, not work it does. (Emphasis on *exact*: fp/int8 MACs cannot deliver this without
error.)

# The fair comparison (neither hype nor false modesty)

- **On raw op *count*, a GPU does more.** A large GPU issues hundreds of TOPS of int8 MACs. Our 4,320
  GOPS of node-ops is a smaller *number*.
- **But the ops are not equivalent.** Our op is **exact + reversible + self-certified + 0-DSP +
  low-energy**; a GPU's MAC is **approximate + irreversible + uncertified + multiplier-bound**. Counting
  ours against theirs on TOPS is like comparing a locksmith's key-cuts to a demolition crew's swings —
  both are "operations," but they buy different things.
- **The right statement:** we are counting a *different, higher-guarantee* operation — a certified
  reversible exact group action — delivered at **~zero silicon cost per op** (routing, not multipliers).
  The 4,320 GOPS is 4.32 billion of *those* per second, at ~1.3 W and 0 DSP; the ~650-TOPS-equivalent is
  how much conventional exact arithmetic that displaces.

# Reading the 4,320 GOPS — the honest summary

- **What it is:** 4,320 billion **exact, reversible, certified group-action ops/sec** on 17,280 nodes,
  realised as routing (0 DSP), at ~1.28 W fabric.
- **What it is *not*:** it is **not** 4,320 GOPS of floating-point MACs, and it should not be set against
  a GPU's TOPS as if the ops were the same. Different unit, different guarantees, different cost.
- **The equivalence, for intuition only:** each op ≈ ~150 exact mul-adds it never performs →
  ~650-TOPS-equivalent of exact arithmetic displaced. Stated as an *equivalence*, not a throughput
  claim.
- **Efficiency (measured):** ~3.4 TOPS/W on the *node-op* basis; far higher if quoted on the
  exact-arithmetic-equivalent basis — but the load-bearing, non-controversial numbers are the measured
  ones: **4,320 GOPS, 0 DSP, ~1.28 W, exact and reversible.**

# One line

Our op is not a multiply-accumulate — it is an **exact, reversible, self-certified group action
delivered by a wire**; the 4,320 GOPS counts *those*, each worth ~150 exact mul-adds it never has to
do, which is why the die runs the whole machine at ~1.3 W and zero DSP.

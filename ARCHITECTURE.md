# Architecture

## The carrier
The state space is the **120 unit icosians** — the binary icosahedral group 2I, a set of
unit quaternions with golden-ratio coordinates. These 120 points are one of the classical
constructions of the **E8 lattice** (Conway & Sloane), and their rotation group is the H4
Coxeter symmetry of the 600-cell.

## Exact golden arithmetic
Every value is a quaternion whose four components are **golden pairs** `(a,b) = a + b·φ`
with `φ² = φ + 1`, `a,b` exact integers. The multiply rule falls straight out of the ring:

```
(a,b)·(c,d) = (ac + bd,  ad + bc + bd)      # golden_mul
```

Quaternion multiply is the Hamilton product over these pairs (`golden_qmul`: 16 golden
muls + 12 golden adds). There is **no floating point anywhere** — results are exact in ℤ[φ].

## The tick
`C(q) = g₅ · q · g₆` (left-multiply by an order-5 element, right by an order-6), followed
by a dyadic normalize that pulls out common factors of 2 (value unchanged). C has order 30:

```
C¹⁵ = −I   (antipode)        C³⁰ = +I   (return)
```

## Two views of the same operator — and which one is the compute
- **Arithmetic view** (`golden_machine`): stores the exact 9-word value at each node and
  applies C by real quaternion arithmetic. This is the *value-exact proof* — it is what the
  silicon verification (`C¹⁵ = −I`) exercises. One time-multiplexed ALU, ~128 DSP.
- **Permutation view** (`prime_group_tick`): C relabels the 120 vertices, so its action on
  the *carrier* is a fixed permutation — all 120 nodes advance in **one combinational cycle,
  zero DSP**. Because the state never leaves the carrier, this is the natural, fully-parallel
  form of the group computation; the arithmetic engine's job is to *certify* it, not to be
  the throughput path.

## The machine and its optimization
`golden_machine` runs an in-place schedule: one `golden_tick` scanned across 120 slots,
one scan = one carrier tick. Pipelined variants keep a per-node index in a shift register
alongside the datapath so each result self-times back to its own slot:
- `*_p` — tick pipelined at the qmul boundaries (3 stages).
- `*_p2` — qmul split internally (mul | add-tree).
- `*_p3` — **normalize split 4+4** — this was the true critical path; splitting it is what
  moved fmax (~30 → ~90 MHz on silicon).
- `*_simd` — N parallel engines (N nodes per cycle), verified in simulation at N=4 and
  N=8 (C¹⁵ = −I exact). Silicon build pending: early synthesis runs were terminated by a
  host out-of-memory guard under memory pressure — not an RTL issue — and complete given
  adequate memory headroom.

## The programmable machine (emulation)
`machine/Lattice_Machine_emulator.py` defines a register ISA on the same golden ALU:
32 golden registers, node-addressable memory, `GADD/GSUB/GMUL/GNEG`, `LOAD/STORE`, a
comparative-split `CMP` producing a sign flag, and conditional control flow
(`JZ/JNZ/JLT/JGT`). It executes general programs (factorial, fibonacci) correctly.

## The language (emulation)
`machine/PRIME_interpreter.py` is a declarative layer: a program is a **ledger**
(`left = right`) and computing is **relaxing the imbalance to zero** (golden flow, or exact
Newton when a derivative is given). It solves algebraic equations **exactly** in ℤ[φ] —
`x² = 1 + x → φ`, quadratics by multi-injection, `x² = 2 → √2`.

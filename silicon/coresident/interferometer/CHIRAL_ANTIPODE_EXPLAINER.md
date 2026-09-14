% Chirality and the Antipode on the Icosian Carrier — Explainer
% The left/right degree of freedom, the A5 magnitude sector, and the fold as a free cross-plate bridge
% 14 SEP 2026

## What this is

The icosian carrier — the 120 unit quaternions of the binary icosahedral group **2I**, the vertices of the
600-cell — is the substrate that does the exact compute and holds the persistent memory. This note is about
a degree of freedom that was sitting inside it unused: **chirality**. A quaternion can be multiplied on the
**left** and on the **right**, independently. Those are two separate, commuting motions, and the ordinary
tick uses only their diagonal. Opening them up gives a larger operation space, a distinguished
magnitude-preserving sub-sector, and — through the carrier's **antipode** — a free, exact bridge between
plates that doubles as an error check.

Everything below is either exact algebra on the group or a verilated simulation. Because the machine is
exact and deterministic, **simulation is bit-identical to silicon**; each claim is tagged with how it was
checked.

## The degree of freedom: one double rotation

The unit quaternions form the 3-sphere, and its rotation group factors as

$$SO(4) \;=\; \big(SU(2)_L \times SU(2)_R\big)/\{\pm 1\}.$$

Concretely: for group elements *g, h* the map $q \mapsto g\,q\,h$ is a rotation of the carrier, and the
**left** factor *g* and the **right** factor *h* are independent — they commute (associativity). Every motion
of the carrier is therefore a **double rotation**: an independent left angle and right angle.

The compute tick is $C(q) = G_5\, q\, G_6$ — it uses both sides, but locked together on the **diagonal** (one
combined step). The left and right factors are the chirality the tick leaves on the table.

*Checked (exact group table):* left and right actions commute; the full two-sided operation set
$\{q \mapsto g\,q\,h\}$ has **7200** members ($= 120^2/|\{\pm1\}|$) versus **120** one-sided — a ~60× larger
transform/frame space.

## What the framework invites

Rather than bolt on a design, we let the carrier show its own structure. Three exact facts:

1. **The phase clock is two clocks.** $G_5$ has order 5, $G_6$ has order 6. The 30 tick-phases are exactly
   the 30 distinct pairs $(G_5^{\,k}, G_6^{\,k})$ — a **left clock (mod 5) × right clock (mod 6)**, tied
   together on the diagonal by the Chinese Remainder Theorem. Chirality lets you drive the two clocks
   *independently*: a **factored** address, not a bigger one.

2. **The fold is chiral.** The fold $C^{15} = -1$ decomposes as $G_5^{15} = I$ (the **left** holonomy has
   closed, $15 = 3\cdot 5$) and $G_6^{15} = -1$ (the **right** is at its half-turn, $15 \bmod 6 = 3 = 6/2$).
   The fold is the coincidence of left-closure and right half-turn.

3. **The magnitude-preserving sector is exactly A5.** Of the 7200 two-sided operations, **precisely 60** fix
   the real part of every node — the quantity that carries the native (Born) magnitude. Those 60 are the
   **conjugations** $q \mapsto g\,q\,g^{-1}$ (the inner automorphisms), and they form $|2I|/\{\pm1\} = 60 =
   A_5$, the icosahedral rotation group. So the operation space splits cleanly into a norm-preserving
   *routing* sector (60) and a scalar-moving *transform* sector (the rest).

## The conjugation (A5) engine

The 60 conjugations are the framework's distinguished chiral sector: a single selectable knob *g* drives the
rotation $q \mapsto g\,q\,g^{-1}$, it **preserves the carrier's magnitude self-cert by construction** (it is
an isometry that fixes the real part), and its parity mirror is simply "rotate by $g^{-1}$". Data written onto
the carrier is transported by the rotation and recalled by rotating back.

*Built / verilated (`conjugation_cpu`):* write → rotate by *g* three times → rotate by $g^{-1}$ three times →
recall, **0 errors, 0 self-cert failures**; the parity mirror (rotate by *g* vs $g^{-1}$) is a genuinely
distinct transport (110/120 nodes differ).

## Parity, and the antipode as a free cross-plate bridge

The architecture places 72 plates as 36 "up" and 36 "down". Chirality gives that pairing meaning: **up/down
is a parity axis** (left ↔ right handedness), orthogonal to the dual ring's existing **time axis** (the tick
*C* versus its inverse $C^{-1}$). The mesh natively carries a T × P structure.

The right seam between a pair is not an arbitrary wire — it is the carrier's **antipode** $q \mapsto -q$:

- The antipode **is the fold**: $C^{15} = -1$ acts as $q \mapsto -q$. *(exact)*
- It is **central**, so $C(-q) = -C(q)$: an antipodal cross-link is **static — it never re-routes** under the
  tick. *(exact)*
- The antipodal classes are $2I/\{\pm1\} = 60 = A_5$ — the same 60 as the magnitude sector; up and down are
  the two sheets of the **spin double cover** $2I \to I$, and the parity bit is the spinor sign. *(exact)*

## What it means for memory

1. **A free, exact, tick-stable bridge between the paired plates.** The fold wires up ↔ down at no routing
   cost; the pair is one connected store rather than two isolated ones.

2. **The plate is the top address bit.** Up/down = the two double-cover sheets. Because the stored magnitude
   is a value we *set* per node (a tunable constant), a node and its antipode are independent cells, so
   "which sheet" is a real, physically-separated address dimension.

3. **Phase determines the plate.** At $t = 15$ the up plate holds exactly what the down plate held at $t = 0$
   — the fold swaps them. The recall map $(\text{node}, \text{plate}) = f(\text{home}, t)$ is fully
   deterministic.

4. **A free per-node parity / error-check layer.** Seed the down plate as the antipodal mirror of the up
   plate; because $-1$ is central, the two copies stay antipodal partners at **every tick with no cross-plate
   transport**. The invariant $\text{up}[X] = \text{down}[-X]$ holds indefinitely, and any single-plate fault
   breaks it — detected, anchored at the fold (the consensus point).

*Built / verilated (`antipode_mesh`, 480 nodes):* the invariant holds after 7 ticks (0 violations); at
$t=15$ the up plate equals the down plate's $t=0$ contents (120/120 — the fold swaps the plates); recall at
$t=30$ is exact (0 mismatches); a corrupted node breaks the invariant (detected). Lint-clean at the full 72
plates.

## Capacity — the honest ledger

Two separate ledgers, kept apart:

- **Storage positions** are linear in nodes and capped by geometry: **120 per plate** (the group order),
  **8,640 across 72 plates**, each with **× N_s radial pages** (24 / 47 / 93 at 16 / 32 / 64-bit word) **× 30
  tick-phases**. Chirality does **not** add positions.
- **Operation / frame reach** is where chirality lives: up to **7200** two-sided operations per pair versus
  120 one-sided, of which the **60 = A5** are magnitude-preserving (safe routing) and the rest move the
  scalar (transform). The 30-phase address is itself a 5 × 6 product.

The antipode is therefore a **capacity-versus-integrity dial**, not a capacity cost: spend an up/down pair on
**2× independent cells** (the full 8,640) *or* on a **self-checking mirror** (4,320 logical words with
free per-node parity). The bridge is free either way. *(An earlier draft mistakenly collapsed storage to 60
antipodal cells; that 60 is the self-cert/routing structure, not a cap — the payload magnitude is a written
constant, so antipodal nodes are independent.)*

## Honest status

- The chiral structure, the A5 magnitude sector, the phase factorisation, and the fold/antipode identities
  are **exact algebra on the group** (framework-derived).
- The engines (`conjugation_cpu`, the replicated `chiral_mesh`, the parity `parity_mesh`, the antipodal
  `antipode_mesh`) are **verilated**, each shadowed by an independent software model; results above are the
  simulation output. Exact ⇒ these are the silicon results on re-plug.
- Framed as compute / memory throughout; no mass–energy equivalence is invoked.

## Looking ahead

1. **A single capstone plate-pair** folding the T × P axes and the antipodal seam together with the tick,
   select, and magnitude engines — then replicated to 72.
2. **The isoclinic / Hopf sub-family** — the double rotations with equal left and right angle tile the
   3-sphere into parallel fibres; an untouched structuring lever for the store.
3. **Pin the radial depth N_s on fabric** — the real capacity lever — and read the parity bit through a
   sign/phase-sensitive path (the magnitude port is blind to it by design).

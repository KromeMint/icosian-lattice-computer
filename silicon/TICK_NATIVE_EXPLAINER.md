% IAM — the Icosahedral Architecture Manifold (a.k.a. the CSD, Computational Strangelet Device)
% the tick is the primitive — sieve, primality, and factoring without multipliers · golden ring ℤ[φ]
% 160005Z SEP 26 · KromeMint/icosian-lattice-computer

# 1. The one idea

The machine's native operation is the **tick**: an order-30 rotation of the 120-element golden carrier
(2I, the 600-cell's vertices as unit icosians in ℤ[φ]). On the golden ring a tick is **add + shift +
permutation** — never a hardware multiply:

- scaling by φ is a **shift** in the golden base (φ is the fixed point of x = 1 + 1/x, so "×φ" is a carry);
- the Fibonacci/Lucas recurrence Fₖ₊₁ = Fₖ + Fₖ₋₁ is **one add** per step;
- reduction mod m is a **conditional subtract** (residue counter), not a divider;
- a sieve strike is a **counter** hitting zero.

So the honest question for any workload on this machine is: *did we stay in adds/shifts (native, 0 DSP), or
did we import a multiplier?* This build answers it for primality and factoring.

# 2. Where multiplies sneak in (and why the sieve never pays them)

Computing Fₙ mod m two ways, counting operations (`compiler` sim, exact):

| method | multiplies | adds | steps | native? |
|--------|-----------:|-----:|------:|---------|
| **linear tick** (Fₖ₊₁=Fₖ+Fₖ₋₁, one add/tick) | **0** | ~n | O(n) | yes — add + conditional-subtract only |
| fast doubling (F₂ₖ = Fₖ(2Fₖ₊₁−Fₖ)) | ~3·log₂n | 0 | O(log n) | **no** — the ×2 and the products are a binary multiplier |

Fast doubling buys O(log n) *step count* by importing a multiplier the tick machine does not natively have.
The linear tick is genuinely multiply-free and divide-free (invariant a,b < m ⇒ a+b < 2m ⇒ **one** conditional
subtract; verified over 3×10⁵ steps against an independent oracle) — but it is O(n) serial per number.

The **sieve** resolves the tension: it is also pure tick (residue counters = add + conditional-subtract, **0
DSP**), and it is fast because it strikes composites **in parallel across the number line** — it never tests a
single n with O(n) work, and it never multiplies. That is the machine's true primality primitive.

# 3. Primality, the native way — the Frobenius fold

Primality is not bolted on; it is the carrier's own fold. Raising the carrier to the p-th power lands it on a
native axis exactly at primes:

- p ≡ ±1 mod 5 (**split**): φᵖ ≡ φ  (mod p)
- p ≡ ±2 mod 5 (**inert**): φᵖ ≡ 1−φ = σ(φ) — **the fold axis** (σ = the Galois conjugate = C¹⁵ = −I)

Equivalently Fₚ ≡ (5|p) mod p. Verified 2,259/2,259 primes in [7, 20000]; the strong Lucas test *is* this fold
acting at exponent p (Baillie–PSW: 0 counterexample < 2⁶⁴, confirmed here with 0 escapes across 31 base-2 strong
pseudoprimes + 33 Carmichael numbers). The wheel-30 pre-filter is native (the tick period is 30 = 2·3·5).

**Honest note on the Lucas finder.** A fixed-area Lucas *tester* (fast-doubling, `finder72`) fits any n ≤ 2³² in
constant fabric — but it pays the multiplier of §2. That is a real engineering trade (fixed area & unbounded n vs
0-DSP), not a more-native method. The sieve is the tick-native one; the Lucas tester is the fixed-area one.

# 4. Two things the teardown surfaced

**Chiral eigenbasis — real math, no speedup (honest null).** In the eigenbasis the coupled Lucas pair
diagonalizes into two independent chains φⁿ ‖ ψⁿ (ψ = 1−φ, the right fold-eigendirection); the conjugate is the
free Frobenius fold (t → −t), verified 3000/3000. But the halves are lopsided (Lucas engine 75.7 vs base-2
Fermat 24.5 modmuls), so running them as left ‖ right buys **~1.01×**, not 2×. The basis is correct; the
wall-clock win is not. The only real speed knob for the tester is a Montgomery multiplier.

**Perfect square = fold-degenerate → a factoring lane.** A perfect square is exactly the number with **no inert
eigendirection** (φ, ψ collapse; no D with Jacobi −1) — verified exact over odd n < 2×10⁵, 0 mismatches. Turned
into a factoring engine: Fermat's n = a²−b² becomes **two coupled additive counters** — the a-counter advances
r = a²−n by +2a+1, and a square-detector advances s² by +2s+1 — so the **hot loop is add/shift only, 0 multiplies,
0 divides** (the perfect-square = fold insight is the hot primitive). Validated 10/10 vs `sympy.factorint`.

| factor gap | factored | hot-loop multiplies | hot-loop divides | adds |
|-----------:|:--------:|:-------------------:|:----------------:|-----:|
| ~12        | yes | 0 | 0 | 0 |
| ~4,000     | yes | 0 | 0 | 0 |
| ~40,000    | yes | 0 | 0 | ~30k |
| ~400,000   | yes | 0 | 0 | ~365k |

Honest boundary: Fermat is near-instant for close factors and linear in the factor gap otherwise — a native
*primitive* + a factoring lane, not a general subexponential factorizer. The general version is
**congruence-of-squares** (Dixon / quadratic sieve), which reuses this same native square-detector plus the native
sieve for smoothness — and stays tick-native. **Now built** (`compiler/congruence_squares.py`): a quadratic sieve
— smoothness by the native polynomial sieve, subset-square by GF(2) XOR, factor by gcd — validated **6/6 on
far-apart semiprimes** (where Fermat goes linear in the factor gap) and **6/6 balanced** vs `sympy.factorint`.

# 5. Current silicon build — sieve72 (tick-native, 0 DSP)

72-lane wheel-30 sieve (`sieve72_core.sv` / `sieve72_top.sv`), full synth → place → **route → bitstream** on
xck26 (KV260), 25 MHz PL clock. Every number below is measured from the routed design; reports in
`silicon/reports/` (repo) and `~/Desktop/KV260-scan15/runs/sieve72/` (provenance chain). The `.bit` is at
`silicon/bitstream/sieve72.bit`.

| resource | used | device | % |
|----------|-----:|-------:|--:|
| CLB LUT | **11,802** | 117,120 | 10.1% |
| CLB Registers (FF) | 23,038 | 234,240 | 9.8% |
| **DSP** | **0** | 1,248 | 0% |
| **URAM** | **0** | 64 | 0% |
| Block RAM | 1 | 144 | 0.7% *(ILA debug core only — not compute)* |

- **Timing:** routed **WNS +13.55 ns at 25 MHz — MET** (positive slack; the sieve is not clock-bound here).
- **Power:** total on-chip **2.517 W** (Vivado routed estimate: 2.217 W dynamic + 0.299 W static). Measured
  board anchor 3.524 W (INA260, U-Boot).

**The thesis, in silicon.** The tick-native sieve is **11,802 LUT / 0 DSP**. The Lucas fast-doubling finder
(`finder72`, §3) is **42,437 LUT / 0 DSP** for the same 72 lanes — **~3.6× the fabric** — because it imports the
multiplier of §2. Same task, same board; the multiplier-free path is dramatically leaner. This is the whole
argument made concrete: stay in the tick.

# 6. Honest ledger

- **Measured (silicon/OOC synth):** the sieve72 utilization/timing/power in §5 (reports in `silicon/reports/`);
  single-engine board power 3.524 W (INA260, U-Boot).
- **Sim, exact vs oracle:** linear-tick 0-multiply (3×10⁵ steps); Frobenius-fold signature 2259/2259; BPSW 0/0
  to 10⁶ + 0 escapes on 64 hard composites; factoring lane 10/10 vs sympy; square = fold-degenerate exact < 2×10⁵.
- **Retracted this build:** the chiral finder "2× latency" — measured 1.01×; the eigenbasis is real, the speedup
  is not.
- Reproducible from `compiler/chiral_finder.py`, `compiler/chiral_stage2.py`, `compiler/native_factor.py`,
  `silicon/rtl/sieve72_*.sv`, `silicon/scripts/sieve72_build.tcl`.

# 7. Native readout — the tick, not an adder (a correction)

The sieve's throughput was readout-bound (§5): a sequential scan drains the 8,640-wide strike one cell/cycle.
The first "fix" reduced the marks with an **adder-tree popcount + XOR-tree checksum** — and that was the same
mistake in a new costume: an adder tree is *arithmetic* and an XOR reduction is *linear algebra*, neither of
which IAM does natively. It worked but ballooned to 42,430 LUT — landing on the multiplier-based Lucas finder's
own footprint. The machine's global operation is the **fold/tick — a permutation**, not a sum. So the survivor
mask (already computed by the 1-cycle strike) is read out by **permuting it past one port per plate** — the
cells' own FFs become the shift chain, NP=72 survivor bits stream out per cycle, no on-chip count or checksum
(scalars are a *consumer-side* act). Measured, OOC synth on xck26:

| readout | LUT | FF | WNS @25 MHz | power | latency | on-chip arithmetic |
|---------|----:|---:|------------:|------:|--------:|--------------------|
| sequential scan (routed) | 11,802 | 23,038 | +13.55 ns ✓ | 2.517 W | 8,641 cyc | yes (a `count+1` adder) |
| adder/XOR fold (OOC only, rejected) | 42,430* | 78,958* | — | — | 3 cyc | **yes — arithmetic + linear algebra** |
| **permutation (routed)** | **17,509** | **23,105** | **+13.47 ns ✓** | **2.518 W** | **120 cyc** | **none** |

\* OOC-synth estimates; never routed (rejected as arithmetic + linear algebra). Note the trap: the permutation
core's *OOC* synth read 34,575 LUT / 77,775 FF, but **place-and-route collapsed it to 17,509 LUT / 23,105 FF** —
read the routed artifact, never the synth estimate.

Validated bit-exact (`tb_sieve72_perm`): the streamed pattern reconstructs the reference count/checksum off-chip.
Routed, the permutation readout costs **+48% LUT over the scan for identical FF, identical power (2.518 vs 2.517 W),
and identical timing (MET)** — while being **72× faster and doing zero arithmetic**. That is the framework's readout.

**Honest limit — this fixes the arithmetic, not the store.** The routed core still holds the 8,640 cells in
**23,105 fabric flip-flops**, which is not native: IAM has its own store — the mass memory, 4 banks × 30 tick-lags
× 93 φ²-shells = **11,160 golden cells per carrier** (`lag_barrel.sv` / `memory_top.sv`), which the tick already
evolves. The native endpoint is to hold the sieve state *in the mass memory* and let the tick both strike and
circulate it — the readout becomes literally the memory advancing under the tick. That is the real next build.

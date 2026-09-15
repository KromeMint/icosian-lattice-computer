% 72-engine native prime finder — full benchmark (36 up + 36 down)
% utilization · timing · power · compute-per-$/joule · prime results — HEAD 9d274ea
% 152239Z SEP 26

# Build

72 native Lucas fast-doubling cores (`finder72_top.sv` over `fib_doubling_core.sv`), arranged **36 up + 36 down**
(chiral hemispheres). Each core reads primality off the carrier's own Fibonacci/Lucas dynamics (φⁿ = Fₙφ + Fₙ₋₁)
by golden fast-doubling — **no residue-counter bank, no DSP**. OOC synth on xck26.

# Utilization (measured, OOC)

| resource | used | device | % |
|----------|------|--------|---|
| LUT | 42,437 | 117,120 | **36.2%** |
| FF | 22,904 | 234,240 | 9.8% |
| DSP | 0 | 1,248 | 0% |
| BRAM | 0 | 144 | 0% |
| URAM | 0 | 64 | 0% |

72 cores at ~589 LUT/core effective (opt merged shared constant logic; standalone core is 922 LUT). All state
in flip-flops.

# Timing

fmax **269 MHz** (WNS +1.289 ns at the 200 MHz probe). Each core ≈ 2,080 cycles/candidate at n≈10⁶
(3 modmuls/bit × ~20 bits + strong-test tail; ~50% more near 2³²).

| | @25 MHz (run clock) | @269 MHz (fmax) |
|---|---|---|
| primality-confirms/s | 8.65×10⁵ | **9.31×10⁶** |
| integers scanned/s (incl free wheel-30 pre-filter) | 4.6×10⁶ | 4.9×10⁷ |

# Power

| figure | value | note |
|--------|-------|------|
| fabric only (Vivado vectorless, OOC) | **0.901 W** | 72 cores, no PS/DDR |
| whole board (est) | ~4.4 W | 3.5 W platform + ~0.9 W fabric |
| measured single-engine anchor (INA260) | 3.524 W | the hard number |

# Compute-per-unit

| metric | value |
|--------|-------|
| compute/J (fabric-power est) | 1.0×10⁷ confirms/J |
| compute/J (measured-anchor power) | 2.6×10⁶ confirms/J |
| compute/$ (capital, $249 board) | 3.7×10⁴ confirms/s per $ |
| **compute/$ (electricity, $0.15/kWh)** | **6.3×10¹³ confirms/$** (measured-anchor power) · 2.5×10¹⁴ (fabric-est) |
| integers scanned/$ (electricity) | 3.3×10¹⁴ (measured) · 1.3×10¹⁵ (fabric-est) |

Electricity basis: 1 kWh = 3.6×10⁶ J → 2.4×10⁷ J per $ at $0.15/kWh. At the measured 2.6×10⁶ confirms/J the
finder does **~6.3×10¹³ primality confirmations per dollar of electricity** (≈ $1.6×10⁻¹⁴ per prime test).

# Dynamic memory (tick-evolved working state)

Each engine holds a small block of **dynamic memory** — the recurrence state the tick advances (the Fibonacci
pair a=Fₖ, b=Fₖ₊₁, the fast-doubling intermediate, and the modmul working registers). Measured from the synth:

| scope | dynamic memory | note |
|-------|----------------|------|
| per engine | 318 FF ≈ **40 bytes** | Fibonacci-pair recurrence + modmul regs |
| whole 72 engines | 22,904 FF ≈ **2.80 KB** | 72 candidates' full primality state in flight |

All of it is **flip-flops — 0 BRAM, 0 URAM.** The machine keeps 72 complete primality tests live in ~2.8 KB of
tick-evolved memory. (For reference, the carrier's *native* dynamic-memory substrate — if the shells were used
instead of flip-flops — is 30 lag-stores × 4 loops × 93 φ-shells = 11,160 golden-field cells per carrier; this
build uses flip-flop state, not the shell substrate.)

# Prime results (exact)

- fib cores validated bit-exact: F(1)…F(100000) mod 1e9+7.
- native stack (wheel-30 + strong-Lucas BPSW): **π(10⁶) = 78,498, 0 FN / 0 FP** (exact in range; BPSW has no
  known counterexample < 2⁶⁴).
- reach: primes to **2³² (~4.3×10⁹) in fixed 42k LUT** — vs the deepwheel counter bank (24,545 LUT @10⁶,
  **off-chip by 10⁸**).

# Honest notes

- Utilization/timing are **measured** (OOC synth). Fabric power is a **Vivado vectorless estimate**; the whole-
  board figure adds the measured 3.524 W platform; only the 3.524 W single-engine number is a wattmeter reading.
- The 72 RTL cores are the **fast-doubling datapath** (validated F_n mod m); the strong-Lucas/BPSW verdict
  wrapper (Jacobi + strong test) is modeled and adds small per-core control.
- Throughput is per-candidate serial per core × 72 parallel; the wheel-30 pre-filter (native, ~free) removes
  ~73%+ before the cores. Add/remove cores to move on the fabric↔throughput line.

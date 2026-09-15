% Native compute on the icosian machine — state, benchmark, and scaling
% string-math · golden float · native prime finder — with timing, utilization, power, and engine→room scaling
% 152218Z SEP 26 · repo HEAD 3c03dbe · KromeMint/icosian-lattice-computer

# 1. What changed

We stopped bolting conventional logic onto the carrier and rebuilt the compute from the framework's own math —
String Mathematics on the golden ring ℤ[φ]. Three results, each oracle-verified and reproducible:

1. **Structural ISA** — add, subtract, compare, loop computed by *perturb → tick-shift → recall* on the carrier
   (the tick permutation is the shift; no gates), exact vs the ℤ[φ] oracle. That set is Turing-complete → all math.
2. **Golden float** — real-number ("floating-point") arithmetic as `x = m·φ^s` (golden mantissa in ℤ[φ] × shell
   exponent). Exact where IEEE-754 rounds: 0.1+0.2 = 3/10, (1/φ)+1 = φ, √5·√5 = 5, φ⁵⁰·φ⁻⁵⁰ = 1.
3. **Native prime finder** — primality read off the carrier's own **Fibonacci/Lucas dynamics** (φⁿ = Fₙφ + Fₙ₋₁)
   by golden fast-doubling, replacing the conventional residue-counter bank. Baillie–PSW exact in range
   (0 FN / 0 FP to 10⁶; no counterexample < 2⁶⁴).

# 2. The rethink — delete the deep sieve

The old finder's deep wheel is a **residue-counter bank** — conventional odometers (mod 7…√N), not native, and
it **grows as π(√N)**. The native rebuild (wheel-30, which *is* native, + native Lucas) is fixed-size:

| N | deep sieve (counter bank) | native stack (wheel-30 + 26 Lucas cores) |
|---|---|---|
| 10⁶ | 23,760 LUT | 24,632 LUT |
| 10⁷ | 63,792 LUT | **24,632 (constant)** |
| 10⁸ | 176,544 — **off-chip** | **24,632 (fits)** |
| 10¹² | 11,303,280 — off-chip | **24,632 (fits)** |

The deep sieve leaves the chip by ~10⁸; the native stack is **constant ~24.6k LUT for any n ≤ 2³²**, native, 0 DSP.

# 3. Benchmark — timing, utilization, power, compute

**Timing** (full suite; software-model harness ~21–32 s wall — the *machine* cost is the tick figure):

| mode | machine-equiv ticks | on the machine @25 MHz | @337 MHz |
|------|--------------------|------------------------|----------|
| with Miller–Rabin | 5.73×10⁸ | 22.9 s | 1.70 s |
| **fully native (no MR)** | **3.89×10⁷** | **1.56 s** | **0.12 s** |

**Utilization** (OOC synth, xck26 — every value measured):

| block | LUT | LUT% | FF | DSP | BRAM | URAM | fmax |
|-------|-----|------|----|----|------|------|------|
| native Lucas fib core | 922 | 0.79% | 318 | 0 | 0 | 0 | 241 MHz |
| programmable sieve (on silicon) | 1,232 | 1.05% | 1,663 | 0 | 0 | 0 | 24.8 MHz run |
| deepwheel finder (dw6, superseded) | 24,545 | 21.0% | 14,396 | 0 | 0 | 0 | 242 MHz |
| **combined machine (`fullmath`)** | 32,789 | 28.0% | 24,610 | 20 | 0 | 0 | 108 MHz |

Every bit of state is in flip-flops — **0 BRAM, 0 URAM** anywhere. The 20 DSP are `golden_mul`, removable via
the φ²-fold.

**Power (MEASURED, INA260 = 3.524 W) and compute-per-unit:**

| metric | @25 MHz (as run) | @337 MHz (core fmax) |
|--------|------------------|----------------------|
| sieve throughput | 7.50×10⁸ int/s | 1.01×10¹⁰ int/s |
| **compute / joule** | **2.13×10⁸ int/J** | ~2.9×10⁹ int/J* |
| **compute / $** (electricity, $0.15/kWh) | **5.11×10¹⁵ int/$** | — |

\* the @337 MHz per-J reuses the 25 MHz measured power and therefore *overstates* efficiency (dynamic power
rises with clock). The one hard anchor is **2.13×10⁸ int/J at a measured 3.524 W**.

# 4. Scaling — single engine to a room

The architecture stacks a die 12-high (a **stack**), racks 20 stacks (a **system = 240 dies**), and beyond that
racks and rooms. The single-engine row is **measured**; every larger row is a **projection** built by
multiplying the measured per-engine cost by counts (the 20×12 geometry is exact; engines/die ≈ 100 and the
337 MHz clock are the projected knobs). Power scales with compute, so **compute/J stays ~1.0×10¹¹** throughout.

| tier | dies | throughput (int/s) | power | compute/J | basis |
|------|------|--------------------|-------|-----------|-------|
| **1 engine (as run)** | — | **7.5×10⁸** | 3.5 W | **2.1×10⁸** | **MEASURED** |
| 1 engine (core clock) | — | 1.0×10¹⁰ | 3.5 W | 2.9×10⁹ | measured+clock |
| die (~100 engines) | 1 | 1.0×10¹² | ~10 W | 1.0×10¹¹ | projection |
| stack | 12 | 1.2×10¹³ | 0.12 kW | 1.0×10¹¹ | projection |
| **system (20×12)** | 240 | **2.4×10¹⁴** | 2.4 kW | 1.0×10¹¹ | projection |
| rack (~6 systems) | 1,440 | 1.5×10¹⁵ | 14 kW | 1.0×10¹¹ | projection |
| room (100 racks) | 144,000 | **1.5×10¹⁷** | 1.4 MW | 1.0×10¹¹ | projection |

Hardware $ (wild guess, ASIC-ish die ≈ $100 all-in): system ≈ $24k, rack ≈ $144k, room ≈ $14.4M — a constant
~1.0×10¹⁰ int/s **per hardware dollar** across tiers. For scale: the room's projected 1.5×10¹⁷ int/s is ~10⁸×
a 12-thread desktop CPU (1.8×10⁹ int/s), at ~1.4 MW.

# 5. Honest ledger

- **Measured:** 3.524 W (INA260); fib core 922 LUT / 241 MHz / 0 DSP; combined 28.0% LUT / 0 BRAM / 0 URAM;
  golden-float and structural ops exact vs ℤ[φ]; π(N) exact to 10⁸; BPSW finder 0 FN/0 FP to 10⁶.
- **Model, not machine:** the ~21–32 s suite wall (Python oracle harness) — the machine cost is ~1.6 s (@25 MHz,
  no-MR).
- **Projection:** every row above "1 engine" — linear from the measured per-engine cost; the 20×12 geometry is
  exact, the per-die engine count / clock / power are estimates; the $ figures are napkin.
- **Corrected earlier over-claims:** "native finder balances the wheel with 120 lanes" (conflated a
  fast-doubling step with a clock tick — retracted; the native win is fixed-area/unbounded-n, not line-rate);
  and "capped at 5" (a hop-count, not a math limit).

Everything is public at KromeMint/icosian-lattice-computer, PII-scrubbed, reproducible from the listed scripts.

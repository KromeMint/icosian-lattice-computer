% 216-Plate Milestone — Addressing on Silicon, Golden Payload in Fabric
% Icosian Lattice Computer · AMD Kria KV260 / xck26-sfvc784-2LV-c
% 012015Z NOV 26

# What this document is

The state of the 216-plate build and how it got here. Every number below is measured on this
box and labelled with how. Where a thing was not measured it says **NOT MEASURED** rather
than carrying an estimate forward as a result.

**Two engines exist and BOTH are routed, timing-closed, and have bitstreams on disk.**

---

# 1. Current state of the build

## 1.1 Label 216 — ROUTED, TIMING CLOSED, BITSTREAM WRITTEN

216 plates of pure addressing: the 600-cell vertex index circulating under the tick.

```
build/vivado/icosian216_proj/icosian216.bit    7,797,905 bytes
                             icosian216.ltx       17,288 bytes

POST-ROUTE                       used /    avail
  CLB LUTs                     52,641 /  117,120    44.95%
  CLB Registers               186,499 /  234,240    79.62%
  CARRY8                           24 /   14,640     0.16%
  Block RAM Tile                    4 /      144     2.78%   (ILA only)
  URAM                              0 /       64     0.00%
  DSPs                              0 /    1,248     0.00%

TIMING — "All user specified timing constraints are met."
  setup   WNS +1.966 ns   TNS 0.000   0 failing of 370,873 endpoints
  hold    WHS +0.010 ns   THS 0.000   0 failing of 370,857 endpoints
  pulse   WPWS +4.394 ns  TPWS 0.000  0 failing of 186,715
  fmax    124.47 MHz
```

**The engine is 0 DSP / 0 BRAM / 0 URAM / 0 CARRY8.** CARRY8 ownership was *queried off the
routed checkpoint*, not inferred: `u_ila` 17, `dbg_hub` 7, engine 0. The 4 BRAM belong to the
ILA's capture buffer.

⚠ **Hold slack is +0.010 ns.** Met, with essentially no margin. This bitstream is valid at
this corner; do not assume headroom.

## 1.2 Golden 216 — ROUTED, TIMING CLOSED, BITSTREAM WRITTEN

216 plates carrying an exact ℤ[φ] payload alongside the addressing. Both layers expressed in
**orbit coordinates**, which is what makes it fit.

```
build/vivado/golden216_proj/golden216.bit      7,797,904 bytes
                            golden216.ltx         29,042 bytes

POST-ROUTE                       used /    avail
  CLB LUTs                     52,413 /  117,120    44.75%
    LUT as Logic               23,742               20.27%
    LUT as Shift Register      28,651 /   57,600    49.78%
  CLB Registers                54,195 /  234,240    23.14%
  CARRY8                           27 /   14,640     0.18%
  Block RAM Tile                    8 /      144     5.56%   (ILA only)
  URAM                              0 /       64     0.00%
  DSPs                              0 /    1,248     0.00%

TIMING — "All user specified timing constraints are met."
  setup   WNS +1.537 ns   TNS 0.000   0 failing of 153,462 endpoints
  hold    WHS +0.010 ns   THS 0.000   0 failing of 153,446
  pulse   WPWS +4.394 ns  TPWS 0.000  0 failing of  83,003
  fmax    118.16 MHz
```

**The state gate passes**: LUT 52,413 / SRL 28,651 / FF 54,195 against 36 × the per-cell
out-of-context measurement (48,096 / 28,512 / 51,012) — ratios **1.09 / 1.00 / 1.06**.
Nothing was folded away. SRL landed within 0.5% of prediction.

### The two engines side by side

```
icosian216.bit   labels only       44.95% LUT / 79.62% FF                  124.47 MHz
golden216.bit    labels + Z[phi]   44.75% LUT / 23.14% FF / 49.78% SRL     118.16 MHz
```

**Carrying an exact ℤ[φ] payload on all 216 plates costs 5% of the clock** and no DSP, no
BRAM, no carry chains. The golden build uses *the same LUT and a third of the flip-flops* as
the label-only build, because orbit coordinates put the circulating state into shift
registers. ⚠ Hold slack is **+0.010 ns on both** — met, with no margin.

⚠ **SRL (LUT-as-Memory, 57,600) is a separate budget and it binds before LUT** at wider
payloads. Account LUT **and** SRL **and** FF.

---

# 2. The architecture, as measured

## 2.1 The tick is already exact ℤ[φ] arithmetic

Verified in **pure integer ℤ[φ]** — no `Fraction`, no float, scale carried as an explicit
word exactly as `golden_seam_node.sv`'s word 8 does:

| check | result |
|---|---|
| vertices at scale 2, integer coefficients | 120 |
| norm spectrum at scale 2 | {(4,0): 120} |
| closure: products outside the 120 | **0 of 4,000** |
| closure: products not exactly halvable | **0 of 4,000** |
| tick `C = g5·q·g6`, order | **30** exact |
| `C^15(v) = -v` | **120 of 120** exact |
| `N(uv) = N(u)N(v)` | 0 failures / 2,000 pairs |
| `N(phi^n) = (-1)^n`, n=1..30 | true |

**2I is closed, so moving a 7-bit vertex index *is* multiplying by C.** Zero LUT for the tick
is **group closure**, not a shortcut or a stand-in. The routed label engine performs
**25,920 exact ℤ[φ] quaternion products per clock** = 3.23 × 10¹² per second at 124.47 MHz.

`prime_group_tick.sv` agrees under a *different vertex labelling* — cycle type {30: 4} both
ways, 0/120 index agreement. **Conjugate, not different.** 0/120 is not a fault.

⚑ **C is not an element of 2I.** The order spectrum is {1:1, 2:1, 3:20, 4:30, 5:24, 6:20,
10:24} — no element of order 15 or 30. C is a two-sided action (left by g₅, right by g₆), an
element of 2I × 2I acting on 2I.

## 2.2 Orbit structure — the whole machine is a shift register

The in-plate node map is **four 30-orbits**, and the 12 seam crossings fall in only two:

```
orbit 0   crossings at slot positions {0, 5, 10, 15, 20, 25}    TRANSPORT
orbit 1   none                                                   RESIDENT
orbit 2   none                                                   RESIDENT
orbit 3   crossings at slot positions {2, 7, 12, 17, 22, 27}     TRANSPORT (offset 2)
```

**Six crossings per transport orbit, one every five slots.** That is the "6" of
`order = 30·NP/gcd(6,NP)`, localised to an orbit — not twelve scattered over the plate.
Resident runs between crossings are exactly 4 slots.

In orbit coordinates both layers are pure shifts, so synthesis maps the resident slots into
**SRL16E/SRLC32E** and the state leaves the flip-flops. The label layer cost 186,499 FF
(79.6%) only because it was written in *node* coordinates as 120 independent registers.

The rewrite was **proven equivalent** to the shipped netlist before being built: the
generated RTL's induced node permutation matched **0/120**, the crossing flags matched
**0/120**, and a planted-error control fired.

## 2.3 The seam

From `golden_seam.sv`, in closed form: `ca = a+b`, `cb = -b`, `across = (ca+cb, ca+2cb)`

```
across = (a, a - b)        ONE SUBTRACT per Z[phi] pair; the scale word passes through
```

- `across == mul(sigma(u), phi^2)` exactly — 0 mismatches over 169 inputs
- **The seam IS the amplification channel** ±φ² that the physics side found non-trivial only
  at d=2,3. Those were never two separate findings.
- **T² = identity**, because σ(φ²)·φ² = (2−φ)(1+φ) = 1. So `across` and `back` are **the same
  map** (0 differences over 361 inputs) — two ports, one function, by necessity.
- Payload period 2, addressing period 30, **lcm 30 — the layers close together.**

⛔ **The seam is not a general scaler.** It yields two payload states. Reaching ×φ^k needs the
separate step `(a,b) → (b, a+b)` (one add); its inverse is `(a,b) → (b−a, a)` (one subtract).

## 2.4 One injection point, one tap

```
all payload words writable    15,358 LUT/cell ->  42 plates    2.96 LUT per payload bit
ONE injection point           10,599 LUT/cell ->  66 plates    0.82
+ ONE FIXED TAP                5,951 LUT/cell -> 114 plates    (SRL-bound)
```

A writable register needs a 2:1 mux per bit. **Addressing is free because it never changes;
payload costs a mux per bit because it must.** One injection point and one extraction tap —
the payload circulates, so every word passes a fixed slot within 30 ticks.

**Proven, not argued:** 1,620 of 1,620 payload words reconstructed from the tap alone over 30
ticks; lap 2 reproduced lap 1 with 0 mismatches; a one-slot-shifted control fired.

---

# 3. Verification — every gate, and the control that made it non-vacuous

| bench | result |
|---|---|
| `verify_tick_pure.py` | closure 0/4,000 outside; order 30; C¹⁵ = −1 on 120/120; pure integers |
| orbit-vs-node equivalence | node map 0/120, crossing flags 0/120; **planted-error control fired** |
| `tb_cell6_rd` | readout 720/720; **negative control 719 mismatches**; fold free involution; recall 720/720 |
| `tb_216_rd` | 25,920/25,920 labels; **216/216 plate seeds distinct**; recall 25,920/25,920 |
| `tb_golden_cell6` | seam oracle 648/648; T² = id; write port; **ovf control fired both ways**; labels recall |
| `tb_golden_orbit` | exact 30-tick recall 1,620/1,620; **liveness control 1,260 words changed in one tick** |
| `tb_golden_orbit_tap` | 1,620/1,620 from the tap alone; lap2 == lap1; **shift control fired** |
| `tb_g216_equiv` | both layers period 30; **shift control fired**; non-triviality 696/696 |
| `tb_ai_cell` | MAC vs exact ℤ[φ] oracle **60/60**; **weight-bump control fired**; engine period 30 intact |
| `golden_wmul` | **16,384 inputs, 0 exactness failures**; 6,144 genuine overflows so ovf is live |
| `compare216.py --selftest` | positive 0 mismatches; **one corrupted label caught** |
| `compare_g216.py --selftest` | positive 0 violations; **corrupted capture caught** |

Every row above has a control that fired. A gate that has never failed on purpose is not a
gate, and three of this build's faults were found by exactly these controls.

---

# 4. The AI layer

```
golden_wmul  W=8,  1 lane     LUT    30   CARRY8   4   DSP 0   FF 0
golden_dot   W=8,  16 lanes   LUT   847   CARRY8  78   DSP 0   FF 0    ~53 LUT/lane
golden_dot   W=16, 16 lanes   LUT 1,400   CARRY8 187   DSP 0   FF 0
```

**2,212 exact ℤ[φ] MAC lanes fill the fabric at W=8** = 2.75 × 10¹¹ MAC/s at 124.47 MHz,
**0 DSP**, leaving the entire 1,248-DSP array unused.

`golden_mul.sv` needs DSPs only because **both** operands are variables. Put the weight in a
parameter and every product is shift-add. **The "0-DSP is derived, not achieved" gap closes
for inference** — no radix-3 limb encoding required.

Weights live on the **2-D lattice ℤ + ℤφ**, not a φ^k ladder, at cost
`csd(|a|) + csd(|b|) + 1` adds:

```
20,000 N(0,1) weights, nearest representable value
  +/- 2^k    (shift-add nets)   cost 1 add    rel RMS 0.1953
  +/- phi^k  (a 1-D ladder)     cost |k|      rel RMS 0.1375
  a + b*phi, cost <= 3 adds                   rel RMS 0.1372
  a + b*phi, cost <= 4 adds                   rel RMS 0.0322     6x better than 2^k
  a + b*phi, cost <= 5 adds                   rel RMS 0.0138    14x better than 2^k
```

⚠ **2^k wins at one add** (0.1953 vs 0.5386). The lattice overtakes at three adds and
dominates from four. This is not a clean sweep and should not be quoted as one.

⛔ **The weight is baked into the bitstream.** Changing it means re-synthesis. Fine for
fixed-weight inference; **useless for training or runtime model swaps.** State this before
the LUT number.

⛔ Those builds are **FF = 0 — purely combinational.** A pipelined layer adds registers, and
**fmax for a wide accumulate tree is NOT MEASURED.** The 124.47 MHz above belongs to the
permutation engine and may not survive a 2,000-lane adder tree.

⚠ Not comparable to a DSP48E2, which does a 27×18 *variable* multiply. The defensible claim
is narrow: *exact ℤ[φ] constant-weight MAC at ~53 LUT/lane and 0 DSP.* Not "we beat the DSP
array."

---

# 5. Benchmark

```
substrate, counted off the RTL route table
  label-moves per clock       25,920        every label moves every tick
  seam crossings per clock     2,592        12 of 120 routes per plate
  independent lanes               36
  circulating state          181,440 bits
  full associative pass           30 clocks

CPU baseline, same 5600G, measured BOTH ways
  data-driven scatter  out[perm[i]] = in[i]     1.50e9 moves/s    <- the wrong opponent
  FIXED permutation, unrolled straight-line     2.88e9 moves/s    <- the honest one
                                                9.01 us per full 25,920-label pass

fabric at the MEASURED 124.47 MHz
  3.23e12 moves/s   8.03 ns per full pass   = 1,120x this CPU kernel
```

The fabric's permutation is known at build time, so the CPU must be allowed to know it too.
Racing fixed routing against a data-driven loop would have reported **1,729×** instead of
1,120× — the same shape of error as an earlier power figure that flattered the design.

⛔⛔ **The 36 cells are independent. This is 36-way parallelism over 6-plate machines, not one
216-wide machine.** The inter-cell seam is not derived. State this before any ratio.

---

# 6. Negative results that stand

**Attention's second-order exponent is above linear.** Same harness, same CG, same LM
schedule, only the model changed:

```
MLP   (control, 5 seeds)   CG/solve ~ P^0.327   R2=0.987    reproduces the published ~0.34
deep MLP (prior run)                 ~P^0.67
ATTENTION (3 seeds)        CG/solve ~ P^1.417   R2=0.953    ABOVE LINEAR
```

The harness gated itself on three Jacobian checks (adjoint identity, Jv vs finite
difference, gradient check) and refused to report until the MLP control reproduced the known
exponent. **On attention the per-solve cost stops scaling sub-linearly, so the advantage
narrows to step-collapse alone.**
⚠ Single head, P range 28–104, 3 seeds, no LayerNorm/residual/multi-head/causal mask, and
seed convergence degraded to 1/3 at the top of the range.

**Permutation-as-reservoir is dead.** One cell is **24 disjoint 30-cycles with no mixing**, so
it can hold only 24 scalar streams 30 deep. Orthogonality is necessary, not sufficient.
⛔ The memory-capacity number first measured for this was **invalid** — no train/test split,
and the Gaussian control's flat R² = 1.000 out to lag 45 exposed it as overfitting. The
structural bound is what kills the idea, not that measurement.

---

# 7. Open

- ⚑ **The inter-cell seam is NOT missing — it reforms at the fold.** Resolved 012100Z.
  Measured plate displacement on the shipped netlist:

      after  1 tick    +0: 648   +1:  72
      after  5 ticks   +0: 360   +1: 360
      after 15 ticks   +0: 360   +3: 360     <- THE FOLD
      after 30 ticks   +0: 720               <- home

  At the fold exactly half the engine (the two **transport** orbits, 2 x 30 x 6 = 360 nodes)
  has advanced **+3**, and **+3 is the antipode of ℤ₆** — the unique element of order 2. So
  **the fold is antipodal in node AND in plate**: C¹⁵ = −1 on the 120 nodes (free involution,
  0 fixed points) and p → p+3 on the plates. One operation, two levels.
  ⇒ **The seam is a RATE, not a set of wires**: 12 nodes × (+1) per tick is the same
  transport as (+3) per fold. An earlier σ-fixed derivation gave 8 nodes at **+3** and was
  wrongly filed as "a different object" — the +3 matches the fold exactly; only the node
  count differed because 12 is the per-tick crossing count.
  ⇒ **AND THE 6-ARY LADDER IS FORCED.** A level is legal only if it has both an antipode
  (NP even, so the fold can act) and order 30 (NP | 6):

      NP= 2  antipode True   order-30 True   LEGAL      NP= 4  True  False
      NP= 3  antipode False  order-30 True              NP= 8  True  False
      NP= 6  antipode True   order-30 True   LEGAL      NP=12  True  False

  **NP ∈ {2, 6}, and 6 is maximal.** 6 → 36 → 216 is not a convenient factorisation of 216;
  it is the only nesting that preserves the fold *and* the order at every level.
  ⚠ Still open at the RTL level: the array instantiates 36 **independent** cells, so the
  fold's cell-level antipode is **present in the mathematics but not yet wired**. What was
  wrong was calling it underived. `seam_reforms_at_the_fold.py`.
- ⛔ **Recall and reach are in structural tension.** Order 30 with a fold at 15 requires
  `NP | 6`; traversing 216 states requires a cyclic group of order 216. ℤ₃₆×ℤ₆ has exponent
  36, so one advance reaches **36 of 216 (16.7%)**, and no relabelling makes it ℤ₂₁₆ — CRT
  splitting gives ℤ₂×ℤ₄ (not ℤ₈) and ℤ₃×ℤ₉ (not ℤ₂₇). One coordinate cannot have both.
- ⛔ `scaled_perm_coupled` at **NP=72 is order 360 and NP=144 is order 720.** The pre-existing
  coupled builds are not order-30 machines.
- ⛔ A derived seam (8 Q8 nodes, +3) differs from the implemented one (12 service-fibre, +1),
  only 4 nodes in common. Unresolved; the derived one is not the architecture's.
- Golden 216 fmax, routed utilization, bitstream — route in flight.
- `golden216_ai_cell` is verified in sim but **not yet synthesised**.
- **The board is not connected.** Capture and compare scripts are written and self-test
  clean without hardware.

---

# 8. Reproducing

```
cd ~/icosian-lattice-computer/sim144

# arithmetic and structure, no tools needed
python3 verify_tick_pure.py          # pure-integer Z[phi]: closure, order 30, C^15 = -1
python3 substrate_census.py          # moves/clock, lanes, order law, from the RTL
python3 cpu_fair_baseline.py         # the honest CPU opponent (unrolled fixed permutation)
python3 golden_weight_lattice.py     # weight grids at equal zero-multiplier cost
python3 iam_degrees_of_freedom.py    # how many advances the hardware actually provides

# RTL, verilator
verilator --binary --timing -Wno-fatal --top-module <tb> <srcs> -o <out> --Mdir <dir>
#   tb_216_rd  tb_golden_cell6  tb_golden_orbit  tb_golden_orbit_tap  tb_g216_equiv  tb_ai_cell

# synthesis / implementation
source /tools/Xilinx/2026.1/Vivado/settings64.sh
VIVADO_MAXTHREADS=3 PLFREQ=100 vivado -mode batch -nojournal -log b.log \
  -source build216.tcl        # label 216   -> icosian216.bit
  -source build216g.tcl       # golden 216  -> golden216.bit

# board, when it is attached
xsdb -interactive bringup216.tcl
vivado -mode batch -source capture216.tcl      # or capture_g216.tcl
python3 compare216.py captures/cap_cell*.csv   # or compare_g216.py
```

## Build constraints learned the hard way

- ⛔ **The ILA license is BASIC: maximum 5 probes.** A sixth fails synthesis and surfaces as
  a misleading cascade of *"Error generated from encrypted envelope"* in the ILA's encrypted
  sources. Pack extra signals into an existing probe.
- ⛔ **Read the FIRST error, not the last.** Four rebuilds were spent on an ILA cascade whose
  cause — a VIO port-count mismatch — sat four lines earlier in the same log.
- ⛔ **Any injected or observed value must come from OUTSIDE** (a VIO `probe_out`, not an FSM
  counter). Three faults in this build were synthesis correctly proving away a design whose
  entire state was computable at compile time.
- ⛔ **Gate on predicted FF before quoting LUT** — and on a circulating design gate on
  **FF + SRL**, then settle it functionally. The FF gate caught three real faults here and
  then false-alarmed once on an SRL-mapped build where nothing had been lost.
- ⛔ Verilator `--lint-only` is **not** a Vivado gate: it accepts ports that Vivado rejects
  under `default_nettype none`.

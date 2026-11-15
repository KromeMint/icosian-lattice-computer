# The 216 with a real readout — verification, benchmark, and what is still open

**012150Z NOV 26.** Follows `FINDINGS.md` (the 012030Z build). Everything here is measured;
where a number is not measured it says NOT MEASURED.

## 1. The shipped probe was not a readout

`scaled_perm*.sv`'s observable is `acc = ^sq[plate]` — an XOR fold over a plate's 120 nodes.

**That quantity is invariant under any permutation preserving a plate's value multiset**, which
is every one of the **108 plate-local routes** of the 120. It witnesses only the 12 seam
crossings, and it compresses 840 bits into 7. `scaled_perm.sv`'s own header always called it an
anti-trim device; it was never a readout.

⛔ **I first overstated this**, claiming a frozen and a working engine read alike. They do not —
measured `^sq[plate0]` at t=0/15/30 is **99 / 96 / 99**, because the seam does move values
between plates. The narrow claim is the true one and it is sufficient.

Replaced by a 2-level indexed readout (120:1 in-plate, then NP:1) in `scaled_perm_coupled_rd.sv`.
Hierarchical, so it is **cheaper than the XOR tree it replaced**, and it emits real labels.

## 2. Verified in sim, with controls that fired

| bench | result |
|---|---|
| `tb_cell6_rd` A | readout fidelity 720/720 nodes vs the FF-INIT rule, 0 mismatches |
| `tb_cell6_rd` A' | **negative control**: same data vs index+1 → 719 mismatches [FIRED] |
| `tb_cell6_rd` B | t=15 720/720; fold involution=1 free=1 (antipode signature) |
| `tb_cell6_rd` C | t=30 recall 720/720 |
| `tb_cell6_rd` D | on-chip nz=1, eq@15=0, eq@30=1 |
| `tb_216_rd` A | **25,920/25,920 labels** at t=0 vs the FF-INIT rule |
| `tb_216_rd` B | **216 of 216 plate seeds distinct, 0 identical pairs** |
| `tb_216_rd` C | t=30 recall, 25,920/25,920 |
| `compare216.py --selftest` | positive 0 mismatches; **one corrupted label → caught** |

⚑ **eq@15 = 0 is the load-bearing control.** A stopped engine reads eq=1 at every tick, so
without it the recall at 30 is vacuous.

## 3. The FF question is closed — and NOT by the ratio

The 012030Z build's 162,451 / 181,440 = **0.895** looked like plate merging. It was not. It was
constant-bit trimming caused by my own `jn | 7'h01`, which pinned bit 0 high on 118 of 120 slots
and let Vivado prove most of bit-plane 0 constant.

⇒ **A ratio cannot distinguish merging from trimming. Reading all 216 plates can.** Test B did.

With the pattern fixed to `(jn*37+11) % 128`, post-synth FF accounting is **exact**:

      circulating state   216 x 120 x 7 = 181,440
      readout pw          36 x 6 x 7    =   1,512
      cell rd_q           36 x 7        =     252
      array rd_q                        =       7
      SELFCHK shadow      120 x 7       =     840
      eq/nz, 2 deep                     =       4
      ---------------------------------------------
      PREDICTED                           184,055
      MEASURED (u_eng)                    184,055      delta 0

## 4. Fit on the KV260 — post-synth, full board top

    icosian216_top on xck26-sfvc784-2LV-c          util_216_synth.rpt
      CLB LUTs       52,532 / 117,120   44.85%
      CLB Registers 185,788 / 234,240   79.32%
      CARRY8             17 /  14,640    0.12%
      Block RAM Tile      4 /     144    2.78%   <- the ILA's, not the engine's
      URAM                0 /      64    0.00%
      DSPs                0 /   1,248    0.00%

Per instance:

    u_eng  icosian216_rd   51,272 LUT  184,055 FF  0 RAMB36  0 RAMB18  0 URAM  0 DSP
    u_ila  ila_0              812 LUT    1,404 FF  4 RAMB36  115 SRL
    u_ps   bd_wrapper         265 LUT        0 FF
    u_vio  vio_0              132 LUT      303 FF
    top glue                   51 LUT       26 FF

⇒ **The engine is 0 DSP / 0 BRAM / 0 URAM, measured per-instance.**
⛔ **CARRY8 = 17 design-wide and ownership is NOT MEASURED.** The engine RTL has no adder — only
`ns[dst] = sq[src]` and equality compares — so they are expected to be the FSM's `idx+1`,
`tick+1`, `chk+1` plus ILA/VIO internals. **To be confirmed off the routed netlist, not reasoned.**

## 5. Benchmark — and the ratio I nearly inflated

Substrate, counted off the RTL route table:

    label-moves per clock      25,920        (every label moves every tick: the tick IS the perm)
    seam crossings per clock    2,592        (12 of 120 routes per plate)
    independent lanes              36
    circulating state         181,440 bits   all in FF
    full associative pass          30 clocks
    order per cell                 30 ; fold at 15 involution+free ; plate-advance {0,6}

CPU baseline on the same 5600G, **measured both ways**:

    data-driven scatter   out[perm[i]] = in[i]      1.50e9 moves/s   <- WRONG OPPONENT
    FIXED perm, unrolled straight-line code         2.88e9 moves/s   <- the honest one
                                                    9.01 us per full 25,920-label pass

⛔ **I nearly quoted 1,729x** by racing fixed routing against a data-driven loop. The fabric's
permutation is known at build time, so the CPU must be allowed to know it too. Same error shape as
the 15–25 W power estimate that flattered us.

    at 100 MHz:  2.59e12 moves/s =   901x this CPU kernel
    at 150 MHz:  3.89e12 moves/s = 1,352x

⚠ **fmax is NOT MEASURED** — place-and-route was still routing at the time of writing. Every
ratio above is at an ASSUMED clock.

⛔⛔ **36 CELLS ARE INDEPENDENT. This is 36-way parallelism over 6-plate machines, not one
216-wide machine.** The inter-cell seam is not derived. State this before any ratio.

## 6. Co-tenancy with the KV260 DPU — the CO was right and I was wrong

I said the DPU would contend with us for fabric. The measured headroom says otherwise on every
class the DPU is hungriest for:

    DSP     1,248 free (100%)      URAM  64 free (100%, 18.4 Mb)
    BRAM      140 free (97.2%)     VCU    1 free
    LUT    64,588 free (55.1%)     FF    48,452 free (20.7%)   <- the ONLY contended class

⇒ **The two designs are close to resource-complementary**: we eat FF and routing, the DPU eats
DSP/BRAM/URAM. FF at 79.32% is the only real question, and the lever is plate count — 144 plates
is roughly 125,000 FF (53%), leaving ~109,000 free.
⚠ **The DPU's own LUT/FF cost is NOT MEASURED. Vitis AI is not installed on this box** (only
`dpu_eu` device-tree data ships with Vivado). Do not quote DPU resource figures from recall.
⚑ The xck26 has **no hard AI engine** — no AIE resource class exists on the part; that array is
Versal. The KV260's AI story is the DPUCZDX8G **soft core in the PL fabric**.
⚑ Why our state is in FF and not the idle 23 Mb of BRAM/URAM: **the tick permutes all 25,920
labels simultaneously each clock, and a BRAM tile has two ports, not 25,920.** The FF cost buys
the all-at-once permutation. It is structural, not waste.

## 7. Open

- ⛔ **THE INTER-CELL SEAM.** Levels 2 and 3 of the 6x6x6 hierarchy are unjoined and not derived.
  The CO's prediction: a new seam emerges at 216 and it is the next scalar.
- ⛔ `scaled_perm_coupled` at **NP=72 is order 360 and NP=144 is order 720** — the existing
  coupled builds are not order-30 machines. Independent of anything built here.
- ⛔ My derived seam (8 Q8 nodes, +3) is **not** the implemented one (12 service-fibre, +1), only
  4 nodes in common. Unresolved; do not cite mine as the architecture's.
- CARRY8 ownership (section 4).
- fmax, routed utilization, bitstream (place-and-route in flight).

## 8. The lesson that cost the most time this watch

⛔⛔ **PIPELINE LATENCY ON A REGISTERED OBSERVABLE BIT THE BENCH THREE TIMES** — eq is 1 register
deep in the cell and 2 deep in the array, and I sampled it on the edge that produced the state.
Every "failure" was my sampling, not the RTL.
⇒ **Halt, then wait out the pipe. Do not count edges by hand.**

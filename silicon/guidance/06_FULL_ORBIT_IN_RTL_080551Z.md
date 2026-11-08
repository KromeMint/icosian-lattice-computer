# THE FULL ORBIT IN RTL, SYNTHESISED — and three more corrections of mine

**`080551Z NOV 26`** · `silicon/guidance/rtl/{orbit_engine.sv,tb_full_orbit.sv}`
`=== PASS (0 errors) ===` · OOC synth on `xck26`

## THE ENGINE

`orbit_engine.sv` — **generated**, holds the tick as a **fixed wire list** (the 120-permutation
from HIS `machine_init.hex`) plus `fib_lane_shift` for the radius. Angle and radius step
together, in hardware.

```
ORB_RESULT  W=21  LUT=1,326  FF=1,281  DSP=0  BRAM=0  SRL=0  CARRY=4
ORB_TIME          WNS +7.871  WHS +0.133
ORB_FMAX          469.704 MHz
```

**A full orbit engine — angle and radius — in 1,326 LUT and 1,281 FF at 469.7 MHz, 0 DSP.**
1.13% of the KV260's LUTs. DSP cross-checked `get_cells == report_utilization == 0`.

## THE ORBIT, IN HARDWARE

```
k= 0  lab=  0  r=(2,0)               len= 1  ovf=0
k= 1  lab=108  r=(0,2)               len= 2  ovf=0
k=28  lab= 15  r=(392836,635622)     len=29  ovf=0
k=29  lab=116  r=(635622,1028458)    len=30  ovf=0   <- lane full, limb clean
```

* **30 distinct labels, closed, back to label 0.**
* **200 further revolutions — 6,000 ticks — all closed. ZERO angular drift in RTL.**
* Radius **reversible** (STEP×12 then BACK×12 returns the seed) while the angle keeps ticking.
* CONTROL: `tick_en` low freezes the angle; CONTROL: `ovf` clear at the matched width.

## ⛔ THREE MORE OF MY ERRORS, ALL CAUGHT BY GATES

**1. The strobe race — THIRD instance tonight.** I deasserted `rop` in the same time step as
the clock edge. The angle saw `tick_en=1` and the radial lane saw `rop=HOLD`, so the angle ran
perfectly and **the radius never seeded** (`len=0`, `r=(0,0)`). Same bug I hit in `tb_stack`
and `tb_magcert`. ⇒ **always `@(posedge clk); #1 strobe=0;`**

**2. "W=20 is matched to NC=30" — WRONG BY ONE BIT.** The seed is **2**, so the head carries
`2·F_k`, not `F_k`. Measured in RTL at W=20: **`ovf` fired at `len=28`** with head
`(242786,392836) = 2·(F₂₆,F₂₇)`; the next step needs `2·F₂₈ = 635,622` > the 20-bit signed max
`524,287`.

| W | signed max | last clean k | reaches NC=30? |
|---|---|---|---|
| 20 | 524,287 | 27 | no, short by 2 |
| **21** | **1,048,575** | **29** | **YES** |
| 22 | 2,097,151 | 30 | yes |
| 32 | 2,147,483,647 | 44 | yes, 14 wasted |

**The matched width is W=21.** At W=21 the **lane** binds and `ovf` stays clear — confirmed.

**3. "Four non-adjacent nodes" was never the criterion — CONDITIONING is.** Searched all
**8,214,570** four-node bases: **1,838,970 are DEGENERATE (22.39%)** — they do not span R⁴.
That is why 2 of my 3 hand-picked bases returned 180°.
⚑ And **the 600-cell contains exactly-orthonormal 4-frames**, `cond = 1.000000`:
`(26,60,76,118)`, `(15,22,88,99)`, `(68,76,95,116)`, `(64,85,89,114)`, `(29,34,54,113)`.

| basis | cond | L=16 | L=64 | L=256 | L=1024 |
|---|---|---|---|---|---|
| (26,60,76,118) | 1.0000 | 2.611° | 0.708° | 0.2257° | **0.0465° = 167 arcsec** |
| (11,25,62,72) | 7.2687 | 4.572° | 1.004° | 0.2224° | 0.0645° |
| my hand-picked | — | — | — | 0.361° | — |

## THE LANE, SYNTHESISED — W=20 vs W=32

```
W=32   LUT 7,912   FF 7,708   CARRY 24   WNS +7.791   452.694 MHz
W=20   LUT 4,968   FF 4,828   CARRY 16   WNS +7.997   499.251 MHz
       -37.2%      -37.4%     -33%                    +10.3%
```
Both reach the same radial range because the lane caps it — but **W=20 is two steps short of
NC**, so the honest pairing is **W=21**.

## ⛔ STILL NOT MEASURED
* No place-and-route or bitstream for `orbit_engine`. OOC synth only.
* Nothing on silicon.
* The 0.0465° pointing figure is a **host** calculation over 200 random targets; the
  four-node reconstruction is **not** in `orbit_engine` — the engine carries one label.

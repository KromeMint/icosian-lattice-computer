# M51 — THE INTEGER DATAPATH IS **BUILT**: 55 CLB LUT, 25 FF, 0 DSP, 0 CARRY8.

Work-order §3 said the integer datapath *"is not built."* M49 measured the **arithmetic**;
measuring is not building. **It is now built, simulated against the artifact, and synthesised.**

## 1. ⛔⛔⛔ THIS IS **NOT** THE RETRACTED MODULE, AND THE DIFFERENCE IS ONE SHIFT

`rtl/native/native_tick.sv` is retracted (M36): it multiplied raw ℤ[φ] limbs **with no
renormalisation**, so `|g5|² = |g6|² = 4` doubled the limbs every tick and it **overflowed W=24
in 12 ticks — less than half a revolution.**
⇒ **The missing piece was the exact `>>> 2`**, and M49 proved that shift is exact (7,200
halvings, zero remainder, planted odd numerator fires). `rtl/zint/ztick8.sv` has it.
⛔ **Per that retraction's own instruction, I am NOT quoting any ratio against its
195,548 LUT / 13,824 FF.** Those were real measurements of a different, incomplete module.

## 2. THE MODULE — GENERATED FROM THE ORACLE, NOT TYPED
The 8×8 raw matrix has every entry in `{0,±2,±4}`, so a factor of 2 comes out:
`out = (Mhalf·v) >>> 1`, `Mhalf ∈ {0,±1,±2}`.
```
acc[0] = -v[1] +v[2] -v[3] -v[6]        acc[6] = -(v[4] <<< 1)   <- ONE term: a negated wire
acc[1] = -v[0] -v[1] -v[2] -v[7]        acc[7] = -(v[5] <<< 1)   <- ONE term: a negated wire
acc[2] =  v[0] -v[3] +v[6] -v[7]
acc[3] =  v[1] -v[2] -v[3] -v[6]        rows 0..5: four terms each -> 18 adds total
acc[4] =  v[0] -v[1] -v[2] +v[7]        0 MULTIPLIERS
acc[5] = -v[0] -v[3] +v[6] +v[7]
```
**The whole state is 8 limbs × 3 bits = 24 bits**, because the limbs never leave `[-2,2]` over
all 120 nodes and all 30 ticks — **measured, not argued.**
⚑ `exact_fail` is **sticky**: if any tick's `/2` were ever inexact the engine says so permanently
instead of quietly truncating. **A datapath that can round silently is not exact.**

## 3. ⛔ A SIGN BUG I CAUGHT IN MY OWN GENERATOR BEFORE THE FIRST RUN
I emitted `$signed({1'b0, v[c]})` — which **zero-extends**, turning a limb of `-2` (`3'b110`)
into **`+6`**. `v` is already `logic signed`; the concatenation destroyed the very sign it looked
like it was preserving. Caught by reading the generated text, not by a failing test.

## 4. SIMULATION — AGAINST THE ARTIFACT, WITH A PLANTED FAULT FIRST
`SRC`/`DST` are generated from **plate1's own `qmul`** (M13: a model not parsed from the artifact
is a second opinion, not an oracle).
```
ok  PLANTED FAULT: a wrong expectation is detected
ok  ONE TICK matches the oracle on all 120 nodes (960 limb checks)
ok  C^30 == identity on all 120 nodes, IN THE DUT
ok  C^15 == the ANTIPODE on all 120 nodes (the FOLD)
ok  limb range over 120 nodes x 30 ticks = [-2, 2]   (3 bits is enough)
=== PASS (0 errors) ===
```
⚑ **The 30-tick runs feed the DUT's own output back**, so this exercises a **full revolution** —
precisely what the retracted module could not do. The planted fault runs **first**: a testbench
that has never failed proves nothing.

## 5. SYNTHESIS — TWO INDEPENDENT SOURCES, AND A CONTROL BEFORE THE ZERO
⛔ **My first query returned `LUT=0 FF=0` and I did not report it.** A module with eight 3-bit
registers cannot have 0 FF. `synth_design completed successfully` with no errors ⇒ **the query was
wrong, not the design.** Re-run with a cell histogram *and* a positive control
(`total cells in netlist = 97`) so the number could not be an uncontrolled zero.
```
cell histogram : LUT6=26  LUT5=18  LUT4=14  LUT3=8  LUT2=4  -> 70 LUT cells
                 FDRE=25 ; no CARRY8, no DSP, no SRL, GND=1 VCC=1
report_utilization : CLB LUTs 55 | CLB Registers 25 | DSPs 0
```
**The two sources agree and differ only in units** — 70 LUT *cells* pack into 55 CLB LUT *sites*.
⚑ **25 FF = 8 limbs × 3 bits + 1 sticky `exact_fail`.** The entire register budget is accounted
for with nothing left over, which is the check that the FF number is the right FF number.
⚑ **0 DSP *and* 0 CARRY8** — and per the bell, `0 DSP` is not the nativity test; the test is
whether it stayed in adds and shifts, and **the netlist contains no carry chain and no
multiplier at all.**

**Timing: WNS +0.797 ns at a 2.000 ns period, WHS +0.133, 0 failing endpoints of 25.**
⛔⛔ **I AM NOT QUOTING AN fmax FROM THAT.** This project's own measured synth→route derate is
**2.49×** (469.704 → 188.715 MHz). A synthesis slack predicts nothing about routed timing, and
three milestones were once written off exactly that mistake.

## 6. ⛔ WHAT THIS IS **NOT**
- **It is the TICK datapath only.** No amplitudes (`s`), no belt tap, no position readout, no
  `ε` offset. The pair form as a whole is **still not built**.
- **Synthesis only.** No place-and-route, no bitstream, **NO SILICON** per standing order.
- Out-of-context on `xck26-sfvc784-2LV-c`.

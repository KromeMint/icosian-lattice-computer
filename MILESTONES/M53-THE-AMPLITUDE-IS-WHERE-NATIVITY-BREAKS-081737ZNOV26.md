# M53 — THE AMPLITUDE IS WHERE NATIVITY BREAKS. AND M50's RECOMMENDATION WAS WRONG.

Item 4 said *"cost unmeasured either way."* M50 answered the structure (one constant, not two) and
**recommended RUNTIME `s`, explicitly flagging the LUT/FF cost as NOT MEASURED.** Measured now.
⚑ **Neither multiplier was rebuilt** — `rtl/golden_mul_cp.sv` (literal `CA`/`CB`) and
`rtl/golden_mul.sv` (runtime) already exist; these are thin registered wrappers around them.

## 1. ⛔⛔⛔ M50's RECOMMENDATION IS WITHDRAWN
```
design                      DSPs allowed        DSPs FORBIDDEN (true adds+shifts)
s literal, W=16          13 LUT +  4 DSP        410 LUT,  0 DSP,  54 CARRY8
s runtime, W=16          13 LUT +  4 DSP       1237 LUT,  0 DSP, 142 CARRY8
s literal, W=24          17 LUT +  4 DSP        597 LUT,  0 DSP,  99 CARRY8
s runtime, W=24         113 LUT +  8 DSP       2703 LUT,  0 DSP, 318 CARRY8
```
**The LITERAL wins or ties everywhere** — 6.6× on LUTs and 2× on DSPs at W=24 with DSPs allowed,
4.5× with them forbidden. I recommended the runtime register on *architectural* grounds
(generality across eccentricity) while its cost was unmeasured, and the cost is 4.5–6.6×.
⇒ **The generality argument still stands on its own merits; it is now a PRICED choice, not a free
one.** One netlist per eccentricity band versus 4.5× the area is the CO's trade, not mine.

## 2. ⚑⚑⚑ AND THE REAL FINDING: THE AMPLITUDE IS WHERE "ADDS AND SHIFTS" ENDS
```
the whole TICK engine (M51) :  55 CLB LUT, 0 DSP, 0 CARRY8
the amplitude, literal      : 410-597 CLB LUT, 0 DSP, 54-99 CARRY8
the amplitude, runtime      : 1237-2703 CLB LUT, 0 DSP, 142-318 CARRY8
```
**7.5× to 49× the entire tick, for one multiply.** The tick contains **no multiplier and no carry
chain whatsoever**; the moment `s` multiplies the difference arm, **both appear**.
⇒⇒ *"A constant is free ONLY as a literal in the source"* is true of **design effort**, and
**a literal multiply by a ten-bit constant is NOT free in silicon — it is 410 LUT.**
⇒ The bell's instruction was *"ask whether it stayed in adds and shifts."* **It did not.** With
DSPs available it goes to DSPs; with DSPs forbidden it goes to 54–318 CARRY8 chains. **This is the
first part of the guidance datapath that leaves the native arithmetic**, and it is worth saying
plainly rather than reporting `0 DSP` and moving on.
⚑ **Width is a real lever here:** literal W=16 is **410 LUT** vs W=24's **597**. M49 already
measured that *the useful widths are not uniformly spaced* (W=10 equals W=12) — **choosing the
smallest adequate width is worth ~30% of the amplitude's area.**

## 3. ⛔ TWO OF MY OWN NUMBERS FROM THE FIRST RUN WERE ARTIFACTS
- **`DSP=36` for a design with four multiplies.** My Tcl matched `DSP*`, which caught `DSP48E2`
  **plus its eight internal sub-cells** (`DSP_ALU`, `DSP_MULTIPLIER`, `DSP_PREADD`, …): 4 real
  DSPs counted nine times. **M14 had already established to match `REF_NAME` exactly and I did
  not.** Fixed to `$r eq "DSP48E2"`, and `LUT?` so `LUT2..LUT6` match but `LUT6_2` and soft
  macros do not.
- **`amp_lit` and `amp_rt` identical at W=16** looked like a stale elaboration, so I added a
  `top=`/width control. **The control says the identity is REAL:** with a DSP available, a
  constant multiply and a general multiply both cost one DSP pass, so **the literal buys nothing
  at W=16.** ⇒ *A suspicious coincidence is worth a control even when it turns out to be true* —
  the control is what let me keep the number instead of discarding it.

## 4. SCOPE AND CAVEATS
- **Both wrappers include each module's `ovf` check**, a 2W-bit comparison against a sign-extended
  result. That is real logic and it is **inside** every number above; it is not an amplitude cost
  per se. Not separated out — **NOT MEASURED** on its own.
- `FF` rises 49 → 97/145 when DSPs are forbidden (the tool retimes). Recorded, not explained.
- **Synthesis only, out-of-context, `xck26-sfvc784-2LV-c`. No place-and-route, no bitstream, NO
  SILICON** per standing order. **No fmax quoted** — 2.49× synth→route derate on this project.
- Reports kept as evidence: `silicon/guidance/results/v_amp_*.rpt`.

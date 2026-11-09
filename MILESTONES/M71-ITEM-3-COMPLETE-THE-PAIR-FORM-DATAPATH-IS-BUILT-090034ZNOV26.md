# M71 — **ITEM 3 COMPLETE.** THE PAIR-FORM DATAPATH IS BUILT, VERIFIED AND COSTED — AND IN
# CONTEXT IT CONTRADICTS M58 IN BOTH DIRECTIONS.

## 1. THE BLOCKER WAS MINE, AND FIXING IT TOOK ONE LINE PER FILE
M57 found that `ztick8.sv`'s `` `default_nettype none `` **leaked across `read_verilog`** and broke
the pre-existing `golden_mul_cp.sv`. I declined to touch his verified module — correctly — **but
the fix was never in his module. It was in mine:** restore `` `default_nettype wire `` at the end
of my own files so the directive cannot escape.
```
xvlog ztick8 + ztick8_inv + zpair8 + golden_mul_cp : rc=0, 0 errors
```
⇒ **The tick and the golden multipliers now share a compilation unit.** ⚑ I had the diagnosis
right and the ownership wrong for one milestone: *"not editing verified code"* was the right
instinct applied to the wrong file.

## 2. THE COMPLETE DATAPATH — M50's SENTENCE AS A NETLIST
`A·C^k + B·C^-k = ½[(C^k + C^-k) + s·(C^k − C^-k)]`, so: `zpair8` (two counter-rotating arms,
sum and difference) → **four `golden_mul_cp` with `s` as an ELABORATION LITERAL** → add → exact
`>>> 1`. **Everything stays integral; the output is the numerator over `2^(WS+1)` and `a + b·φ` is
never formed.**
⚑ `if (W < 13) $error(...)` at elaboration — **M58 enumerated that `golden_mul_cp`'s `ovf` cannot
fire at W≥13, so the width that makes the check dead is ENFORCED, not assumed in a comment.**

## 3. VERIFIED AGAINST THE EXACT INTEGER MODEL
```
ok  PLANTED FAULT: a wrong expectation is detected
ok  COMPLETE PAIR FORM matches the exact integer model: 1200 limb checks
ok  exact_fail NEVER asserted -- no overflow, every /2 exact
=== PASS (0 errors) ===
```
5 seeds × 30 ticks × 8 limbs, oracle **generated from `plate1`'s own `qmul`/`zmul`**, planted fault
first.

## 4. ⛔⛔⛔ AND THE IN-CONTEXT COST CONTRADICTS M58 BOTH WAYS
```
COMPLETE PAIR FORM : 574 CLB LUT / 50 FF / 0 DSP / 68 CARRY8 / WNS +0.777  (MEETS 500 MHz)
  tick alone (M51)   :  55 LUT / 25 FF /  0 CARRY8 / WNS +0.797
  pair arms  (M52)   : 177 LUT / 49 FF /            WNS +0.788
  amplitude  (M58)   : 186 LUT / 56 FF /            WNS -0.632
```
**AREA IS HIGHER than the sum of parts:** 574 vs 177+186 = **363**, i.e. **+58%**. The extra ~211
LUT and 68 CARRY8 are the `<<< WS` shifts and eight **18-bit** output adders — logic that exists
**only when the pieces are joined.**
**TIMING IS BETTER:** **+0.777 ns** where the amplitude alone read **−0.632**. M58 measured
`golden_mul_cp` with **14-bit free input registers**; in context its operand is `diff`, only **4
bits** sign-extended into the datapath, so most of the multiplier prunes.
⇒⇒ **M58's "THE AMPLITUDE IS THE TIMING BOTTLENECK" WAS AN ARTIFACT OF UNCONSTRAINED OPERANDS —
not how the module is used.** Retracted as a statement about the design; it remains true of a
standalone `golden_mul_cp` with free inputs.
⇒ **YOU CANNOT COST A DATAPATH BY SUMMING STANDALONE MODULES.** Joined, it came out **58% larger
and 1.4 ns faster** than the parts predicted. **Both errors were in my own method, in opposite
directions, and neither would have been visible without building the whole thing.**

## 5. WHERE ITEM 3 NOW STANDS
**Built · simulated against an exact oracle · synthesised · 0 DSP · meets the 500 MHz target at
synthesis.** The datapath carries the tick, its free inverse, the sum/difference decomposition and
the single amplitude literal — in exact ℤ[φ] integers throughout.
⛔ **No place-and-route, no bitstream, NO SILICON** per standing order. **No fmax quoted** — 2.49×
synth→route derate on this project; `+0.777 ns` is slack against a 2.000 ns target, comparative
only. No belt-tap position readout wired in. Reports:
`silicon/guidance/results/pf_util.rpt`, `pf_t.rpt`.

# M63 — THE DIFFERENCE STACK COMPRESSES **POLYNOMIALS**, NOT ORBITS.

M62 concluded the physics belongs on the **inject** arm, not the carrier geometry. First real
measurement from that side: **can the hardware's difference stack carry the orbit radius?**

## 1. THE MECHANISM, AND ITS CONTROL
`arch/rtl/manip_stack.sv` advances `live[k] <= live[k] + live[k+1]` with the top lane held — that
is **Newton forward-difference extrapolation**, which regenerates **polynomials** exactly.
```
CONTROL: n^3 from 4 lanes (0,1,6,6) -> 200 terms, worst error EXACTLY 0.0
         planted fault: perturb d3 -> first mismatch at term 3
```
**Unbounded compression for a cubic, and the planted fault fires.** The record's measured case.

## 2. ⛔ FOR THE ORBIT RADIUS, AT THE DEPTH THAT IS BUILT, IT BUYS NOTHING
```
LANES=4 : seed ticks 0..3  err = 0.000e+00 | tick 4 = 1.2215e+02 m, then 597, 1744, 3949
LANES=8 : seed ticks 0..7  err = 0.000e+00 | tick 8 = 1.7089e-01 m, then 1.49, 7.25, 25.8
LANES=12: seed ticks 0..11 err = 0.000e+00 | tick 12 = 1.5107e-04 m, then 1.9e-3, 1.2e-2
```
| depth | pushes in | useful ticks out (<1 m) | compression |
|---|---|---|---|
| **4 (BUILT)** | 4 | 4 + **0** | **1.0× — none** |
| 8 | 8 | 8 + ~2 | ~1.25× |
| 12 | 12 | 12 + ~5 | ~1.4× |

⇒⇒ **At `LANES=4` the first extrapolated tick is already 122 m out, so the stack reproduces only
the four values it was handed. A re-seed costs `LANES` pushes and returns `LANES` outputs.**
⇒ **The record's *"a cubic string of ANY length is four numbers"* is a statement about POLYNOMIAL
strings. The orbit radius is not one, and the compression does not extend to it.**

## 3. ⛔⛔ TWO OF MY OWN READINGS CORRECTED INSIDE THIS MILESTONE
- **A non-monotonic error curve, flagged by the bell's own rule.** Fixed-30-tick error went
  `L=16 → 307 m` then `L=20 → 842 m` (worse). The bell says *non-monotonic is a bug*. **Checked
  instead of concluded:** it is the Newton remainder product `C(k,L)·d^L` — the binomial grows
  faster than the differences decay over that span (`C(29,4)·d⁴ ≈ 0.45`, matching the measured
  order). **The shape is real; the heuristic correctly sent me to verify rather than to a verdict.**
- **A tautology I nearly published.** My first table read *"ticks to 1 m = LANES"* exactly for
  L=3,4,5,6, with the 1 m / 10 m / 100 m columns **identical**. That is the exact-equality tell:
  `stack_from` fits the Newton polynomial through the **first L points**, so those L are exact *by
  construction*. **"Ticks to budget = LANES" measured my harness, not the mechanism.**
- ⛔ **And I overstated the fix:** I first wrote *"compresses 1:1 — i.e. not at all."* True at the
  built depth, **false as a general claim** — deeper stacks do give ~1.25–1.4×. Corrected above.

## 4. ⇒ WHAT THIS CONSTRAINS, AND WHAT IT DOES NOT
**Constrains:** the inject arm cannot carry a full revolution of the *radius* in a shallow stack.
Either the stack deepens (weak returns), or the orbit is injected **per segment**, or **the
quantity injected is changed to one that IS polynomial in the clock.**
⚑ **That last option is the interesting one and it is NOT measured.** The mechanism is perfect for
polynomials; the question becomes *which orbital quantity is polynomial in the tick* — a real
thread, not a claim I am making tonight.
**Does not constrain:** the physics (M44–M48, validated: J2² ratios 0.4998/0.4999/0.5000, nodal
rate 0.9987), the tick hardware (55 LUT, 0 DSP, 0 CARRY8), or the pair form.

## 5. SCOPE
Host floating point on the **sequence**; the hardware advance is reproduced exactly as written in
`manip_stack.sv`. One eccentricity (e=0.01), one revolution length (30 ticks). **No RTL change, no
synthesis, no silicon.**

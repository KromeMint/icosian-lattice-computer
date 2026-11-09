# Do we need another pair of prop tops? — measured, 090426Z NOV 26

CO: *"have a look at it to see if we can improve it, or if we need to add another pair of
prop tops."* Both questions answered with synthesis numbers, not reasoning.

## 1. IMPROVE FIRST — and the biggest win was a diagnostic, not the orbit

I read the timing report rather than guessing. The critical path was
`u_pf/u_pair/qu_reg[5][2]/C → u_pf/exact_fail_reg/D`: **`golden_mul_cp`'s `ovf`**, a 2W-bit
overflow compare OR'd into `exact_fail`. 15 logic levels, 8 CARRY8.

**M58 had already ruled this and the ruling was never applied.** Retiring it (M79):

| | M75 | M78 | **M79** |
|---|---|---|---|
| CLB LUT | 7,192 | 5,958 | **4,449** |
| CARRY8 | 962 | 790 | **535** |
| W | 27 | 25 | **24** |
| WNS @ 2 ns | −2.035 | −2.193 | **+0.738** |
| radius error | 2.13 m | 5.99 m | 5.99 m |

**−38% LUT from M75, and synthesis slack positive for the first time.**
⛔ **500 MHz is still NOT established** — M51 measured this project's synth→route derate at
**2.49×**, so the 1.262 ns path derates to ~3.14 ns against a 2.000 ns requirement.

### The next improvement, before any new top
**Pipeline the projection.** FF is **50** in a design using 4,449 LUT — the register budget is
essentially untouched. One or two register stages in the 4-term dot product is the cheapest
remaining lever and it is what the 2.49× derate demands. **Not done.**

## 2. THE SECOND CHANNEL — what it costs and what it buys

The tick rotates **both** invariant planes for free, from the same registers. `zorbit2.sv`
(one tick, one amplitude, two projections), synthesised on the same part, 0 DSP:

| | one plane | two planes | 2 × independent zorbit |
|---|---|---|---|
| CLB LUT | 4,449 | **7,645 (+72%)** | 8,898 |
| FF | 50 | **50 — unchanged** | 100 |
| CARRY8 | 535 | 967 | 1,070 |
| WNS | +0.738 | **+0.738 — unchanged** | +0.738 |

⇒ **the second channel is area-only: no extra state, no timing cost**, and it is 14% cheaper
than two separate tops at half the flip-flops.

### What it buys — MEASURED
- the two planes are **orthogonal to 2.3e-17** and together **span R⁴ (rank 4)**;
- **plane A alone is rank 2 and discards 32.04% of the state**;
- the full `num` is reconstructable from the two channels to **2.36e-16**;
- **both planes independently trace a Kepler radius** — plane A against `1 − e cos(84k)` to
  2.2e-16, plane B against `1 − e cos(156k)` to 4.4e-16. Plane B's stride is 13 on the 12°
  grid (= −17 mod 30: the same rotation, opposite orientation in that basis).

### ⛔ What it does NOT buy, stated plainly
1. **It is not a 3-D orbit readout.** The native 3-D form is `r = M(ix,iy)·r_planar`
   (`DERIVATIONS.md` §3.4) and `M` depends on **runtime** parameters, so it needs
   `golden_mul`, not `golden_mul_cp` — M53 priced runtime at 4.5–6.6× the literal version.
   **Rank 4 is NECESSARY for a 3-D readout and plane A cannot supply it, but it is NOT
   SUFFICIENT, and no 3-D orbit has been read out of this RTL.**
2. **It is not a second body.** `num = sum<<WS + s·diff` is computed once, so both planes
   share `s` — the **eccentricity**. Plane B is the *same orbit* on a different phase
   schedule.
   - second body, same seed/epoch → + its own amplitude stage (4 `golden_mul_cp`)
   - second body, own epoch → + its own `zpair8` state and seed = **a full second top**

## 3. RECOMMENDATION

1. **Pipeline the readout first.** It is the cheapest lever left (50 FF used), and it is what
   the 2.49× route derate actually requires. Area is no longer the binding constraint.
2. **Add plane B when you need 3-D or a second phase schedule** — +72% LUT, zero FF, zero
   timing. It is the only route to rank-4 observation. `zorbit2.sv` is committed as an option,
   **not** the default.
3. **Do not add a full second top until there is a second body to propagate.** Plane B shares
   the eccentricity, so it does not give you one.

⛔ Unchanged: no PAR, no bitstream, **no silicon**; the clock is still solved in float; all
orbital mechanics above the carrier is still double precision.

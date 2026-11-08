# THE RADIAL PROPAGATION, IN RTL — and the budget is the LANE, not the limb

**`080503Z NOV 26`** · `silicon/guidance/rtl/tb_orbit.sv` · `=== PASS (0 errors) ===`
Drives the ACTUAL RTL: `rtl/fib_lane_shift.sv` (216 repo) + `rtl/golden_mul_cp.sv`.
**First guidance result on this project that is not a host model.**

## THE MULTIPLY WAS ALREADY BUILT, AND IT IS FREE

`golden_mul_cp` takes `CA`/`CB` as **elaboration constants**, so `x * phi` is
`pa = y ; pb = x + y` — **a wire and one add. No multiplier.** `fib_lane_shift` wraps it into
two-limb `(a,b)` lanes, 30 cells, **fixed taps, no index**: STEP advances the head by `*phi`,
BACK by `*phi^-1`. I did not build a phi-multiply; I used the one that existed.

## MEASURED IN RTL

**A — STEP^k reproduces `phi^k * seed` EXACTLY, limb for limb** against the Fibonacci
recurrence, 12 steps, seed `(2,0)`:

```
k= 1 (0,2)   k= 2 (2,2)   k= 3 (2,4)   k= 4 (4,6)
k= 5 (6,10)  k= 6 (10,16) ...  k=12 (178,288)
```

**B — BACK^k returns the seed EXACTLY.** The radial axis is reversible: 12 STEPs then 12 BACKs
returns `(2,0)`. That is the down arm, in the magnitude.

**C — ⛔ THE HEAD FREEZES AT `len0 == NC`. THE BUDGET IS CELL COUNT, NOT LIMB WIDTH.**

```
k=28  len 29  head (392836,  635622)   tail (0,0)
k=29  len 30  head (635622, 1028458)   tail (2,0)   <- seed reaches the tail, len saturates
k=30..50      head UNCHANGED           ovf NEVER fires
```

* `NC=30` cells ⇒ dynamic range **`phi^29` = 1,149,851x**
* 32-bit limbs would hold `F_46` ⇒ `phi^46` of range — **17 steps the lane cannot deliver**
* **`W=20` holds `F_29` exactly — matched to `NC=30`.** 12 bits per limb are paying for
  range that is unreachable.

**D — CONTROL: HOLD is inert.** Head unchanged over 5 HOLDs.

## ⛔ MY TEST C ASKED THE WRONG QUESTION FIRST

I drove STEP until `ovf` fired and the test **failed, because `ovf` never fires**. I had
assumed limb width was the binding constraint. **The module says otherwise in its own header**
— *"len saturates at NC, so nothing wraps 29->0"* — and I tested for overflow anyway.
⇒ Same family as everything else tonight: I picked the constraint I expected instead of the
one the artifact declares.

## ⇒ AND IT CORRECTS MY HOST MODEL TOO

`tg_propagate2.py` concluded *"radial resolution is set by LIMB WIDTH"* — measured on a host
model with unbounded cell count. **In the hardware the lane binds first.** Both statements are
true of their own object; only the RTL one is true of the machine.
⇒ **RESOLUTION is limb width; RANGE is cell count.** Two different budgets, and I had collapsed
them into one.

## ⛔ STILL NOT MEASURED
* No synth/route of `fib_lane_shift` at `W=20` to confirm the saving is real in LUT/FF.
* No full orbit — angle AND radius stepped together through RTL. A and B are the radial axis
  alone; the angular axis was measured separately (`tg_bench` T1, 120/120).
* Nothing on silicon.

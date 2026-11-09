# M96 — THE φ-LADDER WAS A DEAD INSTANTIATION

`091239Z NOV 26` · head at start `ecf2774` (M95)

---

## ⛔⛔⛔ `orbit_engine.sv` HAS NOT ELABORATED SINCE M20

```
ERROR: [VRFC 10-2063] Module <fib_lane_shift> not found while processing
       module instance <u_rad>  [orbit_engine.sv:88]
XELAB_RC=1
```

**`fib_lane_shift.sv` was NEVER IN GIT** — `git log --all --diff-filter=ADR` returns
empty. It was synthesised and **routed** from `/dev/shm/orbrtl/` — **tmpfs** — on 7–8 Nov,
so the source died with the reboot and only its reports survived.

⛔ **AND I CITED IT ALL WATCH.** The README lists `orbit_engine.sv` in the top stack as
*"pre-existing, FORCE_EN"*, and I repeatedly quoted its line 5 — *"RADIUS =
fib_lane_shift… STEP = ×φ, BACK = ×φ⁻¹, each a wire"* — as evidence that the radius walk
is free, including in M93's and M94's reasoning. **That evidence was a comment above an
instantiation that could not elaborate.** What exposed it was trying to *use* the module
instead of quoting it.

⚑ Repo-wide audit for the same failure: **`fib_lane_shift` and `ring216_4`** are
instantiated and undefined (plus `bd_wrapper`/`ila_0`/`vio_0`, which are Vivado IP and
expected).

## REBUILT TO THE EXISTING PORT CONTRACT — AND THEN REBUILT AGAIN, 27× SMALLER

The committed report gives the target: `LANE_RESULT W=20 LUT=4968 FF=4828 CARRY=16`.
The FF count decodes the lost structure exactly: `NL=4 × NC=30 × 2 limbs × W=20 = 4,800`,
+28 control. **NC=30 is the tick's own period**, not a chosen depth.

**First rebuild matched it: 4,162 LUT / 4,828 FF — the FF count exact.** I took that
match as proof I had recovered the right shape.

⛔⛔ **MATCHING A WASTEFUL ORIGINAL IS NOT CORRECTNESS.** The CO: *"have another look at
your fib lane shift..."*

```
x phi    (a,b) -> (b, a+b)      EXACT
x phi^-1 (a,b) -> (b-a, a)      EXACT -- measured 14,641/14,641 BOTH WAYS
```

So **`BACK` never needed stored history**, and the 30 cells held what **one add**
regenerates. `φ⁻¹` retraces the entire ladder from the top with no stored cells.

| state form | CLB LUT | FF | CARRY8 |
|---|---|---|---|
| committed report (the lost original) | 4,968 | 4,828 | 16 |
| my first rebuild, stored ladder | 4,162 | 4,828 | 6 |
| **head + seed + len** | **152** | **224** | 6 |

**27× fewer LUT, 21× fewer FF**, same behaviour.

## VERIFICATION — Fibonacci as the oracle
`φᵏ` has limbs `(F(k−1), F(k))` exactly, so stepping from `φ⁰` must reproduce the
Fibonacci pairs:
```
FL_SEED  head=(1,0) exp=(1,0) len=1
FL_STEP  steps=29  mismatches=0  len=30
FL_SAT   len=30  head_moved_after_full=0      (saturates, does NOT wrap)
FL_BACK  mismatches=0  len=1                  (retraces exactly)
FL_OVF   lane_flags=0000
```
⛔ **A real bug the TB caught against documented behaviour:** my first cut had
`if (step_ovf)` **outside** the `len < NC` guard, so a saturated lane kept computing
`a+b` from the frozen head and flagged an overflow on **a step never taken** — `ovf=0001`
against `orbit_engine.sv:7`'s *"the head freezes at len==NC and ovf never fires."*

⚑ **WIDTH POSITIVE CONTROL** — the flag is not decorative:

| W | signed max | φᵏ first exceeds | step mismatches | ovf |
|---|---|---|---|---|
| 20 | 524,287 | k=30 (past the 29 taken) | **0/29** | 0000 |
| 12 | 2,047 | **k=18** | **12** (steps 18–29) | **0001** |

⚠ **MEASURED TRADE, recorded in the file:** at W=20 the stored and lean forms are
identical on every gate. At W=12 the stored form could pop uncorrupted history (BACK 0
mismatches) where the lean form recomputes from already-wrapped limbs (BACK 11). **The
overflow is the same event in both and `ovf` fires either way** — stored history only
buys exact recovery of a number that was *already wrong*. Not worth 4,604 FF.

## ⚑ WHAT THIS CONFIRMS, AND WHAT IT COSTS ME
The substance I was citing **holds**: the φ-ladder radius walk really is one add in each
direction, no multiplier in the file. But I asserted it for hours from a comment, and the
real module is **27× cheaper** than the one whose FF count I had treated as validation.
⇒ *A number that matches is not a proof of shape.*

## OPEN
- `ring216_4` is still instantiated and undefined.
- `fib_lane_shift` is rebuilt, not restored — LUT and CARRY8 differ from the lost
  original (4,162 vs 4,968; 6 vs 16 before the lean pass). The committed reports stay as
  the record of what the lost version measured.
- `zdot` is not yet wired into the norm assembly; `zharm3` not wired into the force path.
- The accuracy floor — first-order truncation in the variational derivation — is
  untouched by any of this.

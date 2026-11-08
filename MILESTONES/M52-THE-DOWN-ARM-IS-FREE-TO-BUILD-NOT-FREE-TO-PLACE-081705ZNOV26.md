# M52 — THE DOWN ARM IS FREE TO **BUILD** AND NOT FREE TO **PLACE**.

## 1. ⛔⛔⛔ A PHRASE I HAVE BEEN REPEATING NEEDS A QUALIFIER

My record says: *"the inverse tick is the SAME module with CONJUGATED LITERALS… '216 up and 216
down' is one netlist twice, **0 extra cost**."* **The first half is confirmed; the second is not,
and I had been carrying it unqualified.**

```
                      LUTcell  CLB_LUT   FF   WNS@2.000ns
ztick8_engine              70       55   25     0.797
ztick8_inv_engine          65       53   25     0.797     <- the DOWN arm
zpair8 (both + sum/diff)  209      177   49     0.788
```

**The down arm costs 53 CLB LUT — within 4% of the up arm's 55, not zero.**
⇒ **"0 extra cost" is true of DESIGN EFFORT and LITERALS and false of LUTs.** There is no new
codebook, no new table, no new derivation — `g5`/`g6` are elaboration parameters and the
conjugate pair drops straight in. **But silicon still has to hold 18 more adders.**
⇒ **FREE TO BUILD ≠ FREE TO PLACE.** That distinction is the whole content of this milestone.

## 2. THE CLAIM THAT **DID** HOLD, CHECKED TWO WAYS BEFORE ANY COST WAS QUOTED
```
conj(g5).C(q).conj(g6) == q on 120/120 nodes
FORWARD entry census : {-4:2, -2:16, 0:38, 2:8}   rows [4,4,4,4,4,4,1,1] -> 18 adds
INVERSE entry census : {-4:2, -2:16, 0:38, 2:8}   rows [4,4,4,4,1,1,4,4] -> 18 adds
```
**Identical alphabet, same row multiset** — the two negated-wire rows merely move from positions
6,7 to 4,5. The conjugate pair genuinely *is* `C⁻¹`.

## 3. ⚑⚑ AND THE COMBINE COSTS MORE THAN EITHER ARM
`177 − (55 + 53) = 69 CLB LUT` for `sum`, `diff` and `coincide` — **more than a whole tick.**
⇒ Consistent with this project's standing result: **a seam costs zero, the tick is wires, and
everything that costs is the READOUT.** The arms are not where the area goes.
⚑ `FF = 49 = 2×24 + 1` sticky `exact_fail`. **The register budget is fully accounted for**, which
is the check that the FF number is the right one.
⚑ WNS barely moves (0.797 → 0.788), so the second arm is not a timing problem at synthesis.
⛔ **Still no fmax quoted** — this project's measured synth→route derate is **2.49×**.

## 4. ⚑⚑⚑ THE RECORD'S SHARPEST PREDICTION, NOW VERIFIED IN RTL
*"The arms coincide only at k=0 and k=15 — THE FOLD, `C¹⁵ = −I`, unasked."*
```
ok  ALL 120 nodes: the arms coincide at EXACTLY two phases of 30 (k=15 and k=30)
ok  BOTH arms return home after 30 ticks (C^30 = C^-30 = I)
=== PASS (0 errors) ===
```
⚑ **The gate demanded EXACTLY two**, not "zero at 15". A module whose `diff` were permanently
zero would pass a two-point check and fails this one. **A zero control that is also a uniqueness
claim is worth more than either alone.**

## 5. WHAT THIS IS, AND IS NOT
**Is:** the up/down pair carrier — two counter-rotating arms from one seed, with the free sum arm
and the difference arm that `s` multiplies (M50: `A C^k + B C^-k = ½[(sum) + s(diff)]`, exact to
1.570e-16, so **one** constant on **one** arm).
**Is not:** no `s` multiply instantiated, no `ε` offset, no belt-tap position readout. **The
belt taps already exist in `manip216_top.sv` (`tap0/tap1/tap2`, one an Re=0 node) and were NOT
rebuilt** — proposing to rebuild an existing tap is a mistake the CO has already caught once.
**Synthesis only. No place-and-route, no bitstream, NO SILICON** per standing order.

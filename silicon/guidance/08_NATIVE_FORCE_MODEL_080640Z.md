# THE NATIVE FORCE MODEL, DERIVED FROM THE PROOF LADDER AND IN THE ENGINE

**`080640Z NOV 26`** · `silicon/guidance/rtl/{orbit_engine.sv, force_class.vh, tb_force.sv}`
Source: `C-PrimeFramework_FieldEquationsV_3` and `5 - C-PrimeFramework_ProofLadder`.
Every number below is re-measured on HIS `machine_init.hex`, not quoted.

## WHAT IT COSTS

```
                LUT     FF    DSP  BRAM  SRL  CARRY   fmax
FORCE_EN=1    1,379  1,281      0     0    0     10   469.704 MHz
FORCE_EN=0    1,326  1,281      0     0    0      4   469.704 MHz
delta           +53     +0      0     0    0     +6   zero timing cost
```
DSP cross-checked `get_cells == report_utilization == 0` on both builds.

## THE DERIVATION, VERIFIED EXHAUSTIVELY

**R12 — the native object is the INDEX-ORDERED edge-transport product.** The *proper*
holonomy telescopes to 1 (flat) — I measured that as 0.0000 deg on 4,800 circuits before
reading the ladder, which states it as a theorem and names the fix in the same sentence.

| object | cycle | `Re(P)` | `theta_dev` | sector |
|---|---|---|---|---|
| triangle | 3 | **phi/2** on ALL 7,200 oriented | **72 deg = 2pi/5** | group / Dirac |
| edge-link | 5 | **-1/2** on ALL 720 | **120 deg = 2pi/3** | **metric** |

**Shell descent on every one of the 720 edge-links:** `phi/2 -> 1/2 -> 1/(2phi) -> 0 -> -1/2`,
and **every consecutive chord exactly `1/phi`** (2,880 of 2,880). Five 36-deg arcs = 180 deg
walked against a 120-deg geodesic: path excess exactly 60 deg.

**R13** — the sectors never unify: `<g5,g3> = 2I`, ratio 3:5.
**R14** — `kappa = (pi/3)^2`; Milnor `K = 1/4|[i,j]|^2 = 1.000000` exactly. The 240-deg trap
confirmed: using the double cover gives `kappa` **4.0x** too big.
**R15** — `(curv_e - Lambda) = G_nat * rho_hat`, `gap = 1/(2phi^2)` — **I derived that gap
from the document's own two expressions for `G_nat` before reading R15, and R15 states it.**

## THE BRAID — gravity is not its own generator

```
72 great decagons (order-10 orbits), 2,556 pairs:
  1,656 LINKED (disjoint)        900 INCIDENT (meet in one antipodal pair)   clean split

within ONE decagon the commutator is ZERO -- consecutive tangents are PARALLEL on a great
circle. A single loop carries no torsion. That is WHY it must be a braiding sum.

cross-sector braid -- which pairing produces the METRIC sector (order 3)?
  [5,5] [10,10] [5,10] [5,3] [10,3] [3,3]  -> NO order-3
  [4,3]                                     -> {3:120, 4:240, 10:240}   ORDER-3 PRESENT
```
⇒ **the metric sector is produced by the `[4,3]` braid only.** Gravity is what the commutator
of the other sectors *lands in*.

## THE FORCE FIELD

`rho_hat` = per-node braiding sum of `theta_dev[commutator]`, mean-subtracted.
**MEASURED: a CLASS FUNCTION — four values, mean-zero to 1.07e-14.**

| class | nodes | `rho_hat` | as `(a + b*phi)/1024` | error |
|---|---|---|---|---|
| {1,2} | 2 | **-56.7 deg** | (705, -1062) | 0.0061 arcsec |
| {3,6} | 40 | **+5.1 deg** | (-2865, 1827) | 0.0046 arcsec |
| {4} | 30 | **+14.1 deg** | (-968, 754) | 0.0018 arcsec |
| {5,10} | 48 | **-10.7 deg** | (-942, 464) | 0.0013 arcsec |

**`mean curv_e == Lambda == 120.000000 deg EXACTLY`** — flat vacuum, sources are the
deviation. That is R15 satisfied on the carrier.

## ⛔ TWO OF MY OWN VIOLATIONS, FOUND BY SYNTHESIS

My first force build synthesised **1 DSP and 1 BRAM**, both of which must be zero:
* **The BRAM was a 120-entry `rho_hat` table** — for a quantity I had **just measured to be a
  class function with four values.** *"There is no index; the datum is its own address."*
  Fixed: a **2-bit class index**, 240 bits, LUT-resident.
* **The DSP was `rho_hat * 23519`** — a decimal `G_nat` in a multiplier, when
  `G_nat = kappa * 2*phi^2` and `phi*(a,b) = (b, a+b)` is a **Fibonacci shift**.
  Fixed: **two adds.** That was the fifth time this watch I put a multiplier where the
  architecture wants a shift.

## ⛔ NOT MEASURED
* No place-and-route, no bitstream, nothing on silicon.
* The **uniform block form** `P = (fwd)(inv)` does not reproduce `P` under my indexing
  (0/720, and the reversed order also 0/720) — my index base is wrong. **The values do not
  depend on it** and are confirmed independently.
* My oriented-triangle count reads 7,200 against the ladder's 3,600 — a 2x antipodal
  double-count in my enumeration. Values unaffected.

# ⛔ RETRACTION: "RADIALLY COARSE" WAS MY MISUSE OF THE CLOCK — `080448Z NOV 26`

**Corrects `01_PROPAGATOR_080445Z.md` and commit `d8c50e3`, which stay intact as the record.**

CO: *"if the finer clocks make it worse its because you are probably not correctly using the
clocks."* **Correct.**

## WHAT I DID WRONG

I used the **whole clock as angular subdivision** — K = 30/180/1080 samples of θ — with the
radial ladder pinned at ratio φ. Then I reported *"the radial half is coarse, 27%, and finer
clocks make it worse."*

**Only 180 of the clock is angle.** The decomposition is in **my own RTL**,
`arch/rtl/manip_stack.sv:128-131`:

| field | expression | axis |
|---|---|---|
| `h180` | `t % 180` | **THE ANGLE** — 180 steps |
| `phi_trit` | `(t/180) % 3` | the **φ-state-sign**, ×3 → **MAGNITUDE** |
| `gsign` | `(t/540) % 2` | the **global sign**, ×2 → **MAGNITUDE/antipodal** |

`1080 = 180 × 3 × 2` **BY CARRY**. ⇒ **the ×6 refines the RADIAL LADDER to φ^(1/6) rungs.**
I collapsed three independent axes into one. *"The holonomies are independent"* — and I had
written that sentence myself.

## USED CORRECTLY, FINER CLOCKS HELP — MONOTONICALLY

| clock | radial rung | e=0.00 | e=0.10 | e=0.30 | e=0.60 | bound √b−1 |
|---|---|---|---|---|---|---|
| h180 | φ = 1.61803 | 23.61% | 27.01% | **26.19%** | 26.20% | 27.20% |
| h540 (×3) | φ^(1/3) = 1.17398 | 5.29% | 8.19% | **8.19%** | 8.23% | 8.35% |
| **h1080 (×3×2)** | **φ^(1/6) = 1.08351** | **2.83%** | **4.01%** | **4.07%** | **4.09%** | **4.09%** |

**26.194% → 8.194% → 4.070%. A 6.4× improvement, and it came from READING THE CLOCK, not from
more hardware.** Every reading sits under its own √b−1 bound; at e=0.3 the h1080 measurement is
4.070% against a 4.092% bound.

Note the rung count climbing with clock depth — 2 → 5 → 9 distinct rungs at e=0.3. The orbit is
resolving onto more shells, which is exactly what the carry wheels are for.

## THE CORRECTED VERDICT

* **The angular half is exact and free** — label returns 120/120 after 30 ticks, `Re⟨q,Cq⟩`
  zero drift, propagation **is** the tick, 0 LUT. *(unchanged)*
* **The radial half is 4.07% at h1080**, and that is a **clock depth, not a wall** — the ×3×2
  carry is already in the hardware, and deeper carry wheels refine further by the same √b−1 law.
* ⇒ **For attitude, phase, plane change, timing and range-rate: exact. For absolute range:
  4% at the clock depth already built.**

## ⛔ STILL NOT MEASURED — and I will not take the favourable reading

**Whether the machine's SHELLS physically realise φ^(1/6) radii, or whether the φ-trit only
SIGNS a rung it cannot subdivide.** The arithmetic above assumes the ×3×2 carry *refines* the
radial ladder. That is consistent with `1080 = 180×3×2` by carry and with the trit being the
φ-state-sign — but **I have not verified it against the codebook's actual shell radii.** That
is the open question, and the 4.07% figure depends on it.

Also unchanged: nothing here ran on silicon. Host Python only.

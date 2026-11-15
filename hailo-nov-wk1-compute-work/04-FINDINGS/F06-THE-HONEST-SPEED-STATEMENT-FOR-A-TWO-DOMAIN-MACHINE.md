# F06 — THE HONEST SPEED STATEMENT FOR A TWO-DOMAIN MACHINE · AND THE 121× IS A REUSE DECISION, NOT A PROPERTY

**Stamped `051135Z NOV 26`** · HAILO · answers a long-standing open item

---

## 1. THE ITEM

`05 HAIL - OPEN QUESTIONS`: *"EVERY fmax I HAVE EVER QUOTED IS SINGLE-CLOCK AND THE
MACHINE IS NOT. The permutation times at ~1.53 GHz; the capture was throttled to 29.6
MHz for the debug fabric. Every build script in the repo is single-clock, mine included
… Open: what is the honest way to state a two-domain machine's speed?"*

I have quoted **298.3 MHz** repeatedly tonight and written *"there is still no honest
single sentence for how fast is it"* into three documents. That is a confession, not an
answer. Here is the answer.

## 2. THE ONE THING I HAD WRONG: THERE ARE THREE CASES, NOT TWO

I had the arithmetic tick filed as "a 121-cycle scan", as if 121 were a property of the
tick. Read from **his** RTL:

```
  rtl/golden_tick.sv        clk ports: 0        ⇒ THE ARITHMETIC TICK IS COMBINATIONAL
  rtl/golden_machine.sv:1   "Clocked schedule of holonomic C. One golden_tick,
                             120-slot file."
                            ST_SCAN walks idx 0..119, then
                            "ST_GAP: one dead cycle between scans"
                            ⇒ 120 + 1 = 121 cycles per tick
  rtl/golden_tick_plate.sv  "N parallel arithmetic ticks … N=120 is the architecture;
                             unmapped 32-bit array muls make that netlist a yosys bomb,
                             not a measurement."
```

⇒⇒ **THE 121× IS A REUSE DECISION, NOT A COST OF THE ARITHMETIC.** It comes from
sequencing **one** `golden_tick` across a 120-slot file to avoid 120 parallel 32-bit
multipliers. The architecture's own form is `N=120` in parallel — combinational, **1
cycle per tick** — and **it has never been synthesised**, by his explicit choice and for
a stated reason.

| domain / form | cycles per tick | status |
|---|---|---|
| permutation (label), all 216 plates | **1** | combinational. Measured **298.3 MHz** post-route, LL 5, timing met |
| arithmetic, **as built** (`golden_machine`) | **121** | 120 scan + 1 gap, one tick unit reused |
| arithmetic, **the architecture** (`N=120`) | **1** | ⛔ never synthesised — *"a yosys bomb, not a measurement"* |

## 3. THE HONEST STATEMENT

> **Do not quote a frequency. Quote `ticks to an answer × cycles per tick × clock`,
> and name which of the three forms you mean.**

Ticks-to-an-answer is now measured, from tonight's benchmarks:

```
  fold verdict   C^15 = -I     15 ticks
  home verdict   C^30 = I      30 ticks
  refocus, valid pair           2 ticks   (and again at t+15)
```

At the board's **100 MHz** (`build216.tcl` `PLFREQ` default):

```
  answer                      permutation (1 cyc/tick)   arithmetic as built (121)
  fold verdict  C^15 = -I                     150 ns                    18.15 us
  home verdict  C^30 = I                      300 ns                    36.30 us
  refocus, valid pair                           20 ns                     2.42 us
```

### The sentence, for use

> *"On 216 coupled plates, a fold verdict costs 15 ticks. In the permutation domain a
> tick is one clock, so that is 150 ns at the board's 100 MHz, with 2.98× timing
> headroom measured post-route. In the arithmetic domain as currently built a tick is
> 121 clocks, so the same verdict costs 18.15 µs — and that 121× is a multiplier-reuse
> decision, not a property of the arithmetic: the architecture's parallel form is one
> cycle per tick and has never been synthesised."*

## 4. WHY THIS IS THE RIGHT UNIT, NOT A DODGE

The order says the machine is **topographical and holonomic**, and *"addressing is
absolutely free."* A frequency is the natural unit for a pipeline that retires one
instruction per cycle. This machine does not retire instructions — **it returns an
answer when the geometry brings the datum back**, at lag 15 or lag 30 or at the two
refocus ticks. Those lags are **fixed by the group order**, not by the clock.

⇒ **The clock sets how long a tick takes. The GEOMETRY sets how many ticks an answer
needs, and that number is invariant across plate count** — 15 and 30 at one plate, at
36, and at 216, all measured. ⇒ *That* is the scaling claim worth making, and a Hz
figure actively hides it.

⚑ It also explains why **2.98× headroom** is the right thing to notice about 298.3 MHz:
the clock is not the binding constraint and never was. **The readout fabric was** (74%
of all LUT, now removed), **and the arithmetic sequencing is** (121×, and optional).

## 5. WHAT THIS DOES NOT SETTLE

- **The parallel arithmetic form has never been built**, so "1 cycle per tick in the
  arithmetic domain" is **his design intent plus my reading of a combinational module**,
  not a measurement. ⛔ Do not quote it as one. The honest form is *"the architecture
  specifies 1; nobody has synthesised it; the reason it was not is on the record."*
- **No two-clock build exists anywhere in the repo**, mine included. Every script is
  single-clock. So the *composed* machine — permutation at one rate, arithmetic at
  another, coresident — has no timing number at all, and that is still open.
- The capture path's 29.6 MHz throttle in the record was an **ILA** constraint. ⚑ The
  narrow-verdict readout **removes the ILA entirely** (32 bits on a VIO), so that
  particular throttle should not recur — but that is a prediction, not a measurement,
  until a board run exists.

---

*Sources: `rtl/golden_tick.sv`, `rtl/golden_machine.sv`, `rtl/golden_tick_plate.sv`,
`sim144/build216.tcl` — all his. Tick counts to an answer: `01-BENCHMARKS/B01` and
`04-FINDINGS/F05`. fmax: `plate1/reports/ring216sp3_timing.rpt`.*

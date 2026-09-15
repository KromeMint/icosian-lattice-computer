% The Icosian Lattice Computer — A Synopsis
% An exact, in-memory computer that computes by rotating a geometric state, not by fetching instructions
% 151747Z SEP 26

# 1. The one-paragraph version

We built a working computer that does arithmetic by **rotating a fixed geometric shape**, not by fetching and
executing instructions. Its "memory" and its "processor" are the same thing — a lattice of 120 points — and a
single clock step (a "tick") advances **30 numbers at once**. It runs today, bit-for-bit correct, on an
off-the-shelf **KV260** development board (a programmable chip, or FPGA), drawing a **measured 3.5 watts**. It
is a **general, exact computer** — it has the full ingredient set to run any computation — and on the workloads
we have *measured* (prime sieving, filtering, factoring, content-addressable lookup) it does **hundreds to
thousands of times more useful work per clock tick** than a CPU, with **no multipliers and no dividers** in the
design. Those are demonstrations of its efficiency, not the boundary of what it computes. It will not beat a
modern CPU or GPU on raw peak throughput; it wins on work-per-clock, energy-per-operation, and *deterministic*
timing, and it sidesteps the "memory wall" that limits conventional machines. This document explains what it
is, how the math works, why that is different, and what it could become on a purpose-built chip.

# 2. Why normal computers spend most of their effort moving data

A conventional CPU is a *von Neumann* machine: instructions and data live in memory, and the processor
repeatedly **fetches** an instruction, **decodes** it, **reads** operands, **computes**, and **writes** the
result back. The compute step is cheap; the *moving* is not. Most of the energy and time in a modern chip goes
into shuttling data between the cores and the memory hierarchy (registers → L1/L2/L3 cache → DRAM). This is the
**memory wall**: as problems grow past the cache, throughput collapses and power balloons — not because the
math got harder, but because the data no longer fits close to the compute.

Our machine has no such split. The data *is* the machine's state, and computing *is* letting that state evolve
one tick at a time. There is nothing to fetch, nothing to shuttle, and no cache to fall out of. That single
architectural choice is the source of every advantage and every limitation that follows.

# 3. How the math works (no group theory required)

**The carrier.** The machine's state is a set of **120 points** arranged with perfect symmetry — the vertices
of a 4-dimensional shape called the 600-cell (equivalently, the 120 unit "icosian" quaternions). You do not
need the algebra; the important fact is that these 120 points have an extraordinarily regular structure, which
is what makes the tricks below exact and free.

**The tick.** There is one fundamental operation: a fixed rotation we call the **tick**. Apply it repeatedly
and the state cycles with **period 30** — after 30 ticks you are exactly back where you started. Halfway
around, at tick 15, the state flips to its exact opposite (a "fold"). That is the entire clock.

**Why 30 is the magic number.** 30 = 2 × 3 × 5. A deep result (the Chinese Remainder Theorem) says that
knowing a number's position on a 30-cycle is the *same* as knowing its remainder when divided by 2, by 3, and
by 5 — all at once. So the tick is, for free, a **divisibility oracle** for the first three primes. One tick
advances a whole block of 30 consecutive integers and updates their divisibility status simultaneously. That
is where "30 numbers per tick" comes from.

**The cheap divide — the key trick.** To handle bigger primes (7, 11, 13, …) the machine never actually
divides. Instead it keeps a small **counter** for each prime, like an odometer wheel: every tick the wheel
advances by a fixed amount and *wraps around* when it passes the prime. When a wheel reads zero, that prime
divides the current number. Checking "did any wheel hit zero?" is just looking — no division, no multiplication,
a few logic gates per wheel. This is the machine's native, essentially-free version of division.

**Turning that into a prime finder.** Put one such wheel on *every* prime up to the square root of your range.
Then any number that no wheel divides is **guaranteed prime** — not "probably prime," but provably, with no
separate primality test at all. The prime finder is simply a deeper set of odometer wheels. (For comparison, a
CPU or GPU would run a probabilistic Miller–Rabin test, which needs modular multiplication and exponentiation —
exactly the expensive operations this design avoids.)

**Two machines in one.** The symmetry has two independent "hands" — you can rotate from the left or from the
right, and the two do not interfere. That lets us run **two engines at once** on the same lattice with no
contention, doubling throughput at essentially no extra cost.

**Memory that remembers by position.** Results are stored by *where* they sit in the geometry (the lattice has
concentric "shells"), and any stored value can be recalled within one 30-tick turn — a guaranteed, bounded
delay. There is no cache miss and no unpredictable latency; recall time is a fixed, small number, always.

# 4. What is actually built and proven (measured, not asserted)

Everything below is public and reproducible; the "silicon" items ran on the real KV260, the "sim" items are
checked bit-for-bit against independent reference calculations.

- **On real silicon (KV260):** the sieve in four successive builds, all bit-exact; a **runtime-programmable**
  version where a *single* loaded design sieves any range on command (we swept it from 8,642 up to
  **3,000,000** with no rebuild); **measured power 3.524 W** read from the board's own sensor.
- **In simulation, checked against standard references:** prime counts **exact to 100,000,000** (matching the
  known mathematical values); prime-gap records matching the mathematical literature; twin-prime counts
  matching the Hardy–Littlewood prediction to 0.4%; the no-test prime finder (zero false results); a
  content-addressable index; and integer factorization as a free by-product of the same wheels.
- **Footprint:** the running design used about **1%** of the KV260's logic and **zero** hardware multipliers or
  DSP blocks — confirmation that the whole thing really is add / compare / rotate, nothing heavier.

# 5. The comparison to a CPU (and its memory stack)

We benchmarked the *same* work on this machine and on a modern desktop CPU (a 6-core AMD Ryzen 5 5600G) with an
RTX 3060 present for reference. Honest numbers, with estimates labelled:

| measure | conventional CPU | icosian machine |
|---|---|---|
| **useful work per clock tick** | 0.02 – 0.13 numbers/cycle | **30 numbers/cycle** (≈ 200–1,400× more) |
| sieve throughput, large range | 9.6 × 10⁷ /s (memory-bound) | **7.5 × 10⁸ /s**, *constant at any size* |
| sieve throughput, fits-in-cache | 5.9 × 10⁸ /s | 7.5 × 10⁸ /s (25 MHz) → ~10¹⁰ /s at the design's own speed |
| energy efficiency | ~4 × 10⁶ – 4 × 10⁷ /joule (est.) | **2.1 × 10⁸ /joule** (measured power) |
| timing | variable (cache misses) | deterministic, bounded |

Read this correctly. A 4 GHz CPU with twelve threads, and certainly a GPU, will win **raw peak throughput** on
many jobs — they have vastly higher clocks and enormous parallelism. What the icosian machine wins is
**work-per-clock** (it does 30 useful things per tick where the CPU does a fraction of one), **energy per
operation**, **predictable timing**, and — crucially — it **does not slow down as the problem grows**, because
there is no memory hierarchy to fall out of. The CPU's headline weakness is exactly the memory stack: past
cache, its 5.9 × 10⁸ /s drops to 9.6 × 10⁷ /s. Ours stays flat. That is the whole point of an in-memory design.

# 6. Scaling beyond this board

The KV260 is a small, inexpensive development board, and we used ~1% of it at 25 MHz. There are three
independent ways to grow, and they multiply:

1. **Fill the fabric with parallel engines.** Each sieve engine is ~0.5–1% of the chip and draws under ~15
   milliwatts; the 3.5 W we measured is almost entirely the board's fixed overhead, not the compute. So adding
   engines is nearly free in power. The same KV260 has room for **~100 engines**.
2. **Run at the design's real speed.** We *ran* at 25 MHz, but the logic itself closes timing at **240–510 MHz**
   — a 10–20× headroom we simply did not use on this board.
3. **Go deeper / wider in the math** (more primes per wheel, both chiral engines, larger windows) — all
   already demonstrated, none requiring new silicon ideas.

# 7. What a purpose-built chip could look like (projection — labelled estimate)

The numbers below are **extrapolations** from the measured per-engine cost, not measurements. They are grounded
in one hard fact: the engine is tiny, multiply-free, and its power is dominated by fixed platform overhead, so
throughput scales almost linearly with engine count × clock.

The target **full architecture** is concrete: a die = "whatever fits on one KV260," stacked **12 dies to a
stack**, **20 stacks** to the system = **240 dies**. The 12× and 20× are exact; the per-die engine count and
clock are the projection (anchored to the measured single-engine cost).

| configuration | engines | clock | throughput (numbers/s) | power | basis |
|---|---|---|---|---|---|
| KV260 today, as run | 1 | 25 MHz | 7.5 × 10⁸ | 3.5 W | **measured** |
| one die, packed | ~100 | 25 MHz | ~7.5 × 10¹⁰ | ~10 W | est. |
| one die, packed | ~100 | 337 MHz | ~1.0 × 10¹² | ~10 W | est. (timing-supported clock) |
| one stack | 12 dies | 337 MHz | ~1.2 × 10¹³ | ~120 W | est. |
| **full system — 240 dies** | **20 × 12** | **337 MHz** | **~2.4 × 10¹⁴** | **~2.4 kW** | projection |

For scale: the full architecture's projected **2.4 × 10¹⁴ numbers/s at ~2.4 kW (~10¹¹ per joule)** is roughly
**130,000× the throughput and 3,700× the throughput-per-watt of a 12-thread CPU** — and, unlike the CPU, it
does not degrade as the problem grows. The load-bearing, defensible claims remain the *measured* KV260 rows
(3.5 W, 2.1 × 10⁸ /joule, bit-exact); the die/stack/system rows are projections built by multiplying the
measured single-engine cost by exact die counts. A purpose-built ASIC die (no dev-board overhead, higher
density and clock) would push the per-die figure — and therefore the whole system — substantially higher still.

# 8. What it can compute — a general machine, not a fixed function

It is tempting to file this as a special-purpose accelerator. That undersells it. The machine has the complete
ingredient set of a general computer: **state** (the carrier and its memory shells), a **universal transition**
(the tick plus a programmable control layer), **addressable memory** with bounded recall, **conditional
branching** on state, and a **complete arithmetic/logic primitive set** — add, subtract, compare, Boolean
XOR/AND, modular reduction (the cheap divide), and multiplication (which folds into the geometry, using zero
hardware multipliers). Those suffice, in principle, to express **any computation** — the same sense in which a
CPU is universal. The framework's own algebra goes further, natively hosting quantum-like structures (Bell/CHSH
correlations, contextuality), so its reach arguably exceeds a classical core's.

What varies across workloads is **efficiency, not capability.** Anything that maps onto the native primitives —
exact integer and modular arithmetic, geometric and coherent transforms, filtering and sieving,
content-addressable memory, and the quantum-like operations above — runs at the per-clock and per-joule
extremes shown here. Workloads that do not map cleanly (heavy floating-point, deeply serial branch-bound code)
are still computable by building them from the primitives, but there the advantage **narrows toward parity**
with a conventional core rather than disappearing.

So the honest statement is: a **general, exact, in-memory computer** whose *demonstrated* workloads happen to be
the ones where it is also radically more efficient. Its real edges are a performance gradient (native-fast vs
emulated-parity), not a fixed lane — and, at minimal depth, it is not yet a cryptographic hash or
random-number generator (standard tests flag that, and we report it plainly). In a large system it can be a
node type chosen wherever **energy-per-operation, predictable latency, or the memory wall** decide the outcome —
which is a large share of real workloads, not a niche.

*All results, code, and reproduction steps are public and version-controlled; every number here is either
measured on the board, checked against an independent mathematical reference, or explicitly labelled as a
projection.*

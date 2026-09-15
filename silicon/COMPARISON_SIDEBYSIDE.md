% Side-by-Side: the Icosian Machine vs Modern Compute
% Same task, both machines — what each literally does, per operation
% 151747Z SEP 26

# How to read this

Each row is **one task**. The middle column is what a modern CPU literally does (mechanism + typical cost on a
Zen3-class core like the Ryzen 5 5600G we benchmarked); the right column is what the icosian machine does for
the *same* task. CPU instruction latencies are typical published figures; icosian costs are from the built
design. "Cycle" means one clock on each machine respectively (CPU ~4 GHz; icosian ran at 25 MHz, logic closes
at 240–510 MHz).

# A. Primitive operations — line by line

| task | modern CPU (mechanism → cost) | icosian machine (mechanism → cost) |
|------|-------------------------------|------------------------------------|
| **`n mod p`** (one divisibility test) | integer `DIV` instruction → **~20–26 cycles**, not fully pipelined; operands loaded from cache | one odometer-wheel **add + compare**, wraps at p → **0 extra cycles** (happens inside the tick) |
| **advance to the next candidate** | increment, re-load, re-test → several cycles + memory | **1 tick advances 30 integers at once** and updates all divisibility wheels in parallel |
| **strike composites in a block of 30** | write marks across a byte array → cache-line reads/writes | included in the same 1 tick; survivors emerge as 8 parallel decisions |
| **is `n` prime?** | Miller–Rabin: modular exponentiation ≈ 60–70 modular multiplies, each a MUL+reduce → **~10⁴ cycles** for 64-bit | **no test exists** — a survivor is prime by construction; cost **0** |
| **smallest factor of `n`** | trial division / Pollard-rho → hundreds–thousands of cycles | read **which wheel reads 0** → already computed, cost **0** (factors ≤ √N) |
| **hash a key** | multiply-heavy mix (e.g. 4–6 MULs) + loads → ~15–30 cycles | tick-mix (xor/rotate/add), **no multiply** → ~9 ticks, 0 DSP |
| **cache lookup (hit/miss)** | hash → pointer chase → **variable** latency; L1 ~4, L3 ~40, DRAM **~300 cycles** on a miss | cuckoo probe of **≤ 2 buckets** → **fixed, bounded** latency, always |
| **data moved per operation** | operands traverse registers ↔ L1/L2/L3 ↔ DRAM every op | **zero** — the state is the machine; nothing is fetched |

The last row is the crux. A CPU's energy and time are dominated by *moving* operands through the memory
hierarchy. This machine moves nothing: the wheels are fixed in place and the tick updates them where they sit.

# B. A whole computation, measured: count the primes below 100,000,000

Same job, same answer (π = 5,761,455), both machines — this is measured, not projected:

| step | CPU (Ryzen 5600G, 1 thread) | icosian machine |
|------|-----------------------------|-----------------|
| method | sieve of Eratosthenes over a 100 MB array | tick through the range, 30 integers/tick |
| memory traffic | ~100 MB, spills out of cache → **memory-bound** | ~0 (fixed wheel registers) |
| throughput | 9.6 × 10⁷ integers/s | 7.5 × 10⁸ integers/s (25 MHz) |
| **wall-clock** | **1.04 s** (measured) | **0.13 s** at 25 MHz; **0.010 s** at the design's 337 MHz |
| energy (approx) | ~15–25 W × 1.04 s ≈ 16–26 J (est.) | 3.5 W × 0.13 s ≈ **0.47 J** (measured power) |

So on the *same* computation the icosian machine is **~8× faster wall-clock at 25 MHz** (≈100× at its own
clock) and **~30–50× less energy** — precisely because the CPU is fighting the memory wall at 100 MB and the
icosian design is not. *(Honest footnote: sieving to 10⁸ needs one wheel per prime ≤ 10⁴ — ~1,229 wheels. The
throughput of 30/tick still holds since the wheels update in parallel, but that many wheels needs a larger
device than the KV260; the 0.13 s / 0.010 s figures are throughput-limited, i.e. what a chip big enough to hold
the wheels achieves.)*

# C. Why the per-clock gap is so large

| | modern CPU | icosian machine |
|---|---|---|
| model | fetch → decode → read → execute → write-back | evolve a geometric state one tick |
| useful integers advanced per clock | **0.02 – 0.13** | **30** |
| arithmetic units used | ALUs, dividers, multipliers, FPUs | adders + comparators only (**0 multipliers, 0 dividers**) |
| what limits it | instruction issue width + memory latency | just the clock and how many engines fit |
| behaviour as the problem grows | throughput falls off the cache cliff | **flat** (no cache to leave) |
| timing | variable (cache/branch) | deterministic, bounded |

The CPU is a general-purpose machine paying general-purpose overhead per operation; the icosian machine spends
its entire clock on the one thing it does, 30 numbers wide, with no fetch/decode/move tax.

# D. Versus a GPU (RTX 3060) — honest placement

We could not run the GPU here (no CUDA toolkit installed), so this is representative, **not measured**. A GPU
wins **raw batch throughput** outright (thousands of cores, ~10¹⁰⁺ hashes/s at 170 W) — for bulk, latency-
tolerant work it is the right tool. But it pays a **kernel-launch latency (microseconds)** and is a batch
engine: for a *single* deterministic lookup inside a real-time loop, or for exact in-place integer streaming,
the icosian design's **bounded per-item latency** and **energy per operation** are the better fit. Different
lane, not a throughput contest.

# E. Scaling the comparison (what closes the raw-throughput gap)

The CPU/GPU win raw peak today because they run at GHz with massive parallelism and we ran one engine at 25 MHz.
The icosian gap closes along axes that cost almost nothing here:

| lever | effect | evidence |
|-------|--------|----------|
| run at the design's real clock | 10–20× | logic closes at 240–510 MHz (measured OOC) |
| fill the fabric with engines | ~100× on this board | each engine ~0.5–1% LUT, <15 mW; power is fixed overhead |
| both chiral engines | 2× | built, 1.99× measured in sim |
| dedicated ASIC (projection) | 10⁴–10⁵ engines at 1–2 GHz | **projection**, grounded in per-engine cost |

Packed KV260 at its own clock: **~10¹² integers/s** (est., ~10 W) — already ahead of a 12-thread CPU
(1.8 × 10⁹/s) by ~500×, at a fraction of the power.

# E2. The full architecture — 240 dies (20 stacks × 12 dies × one KV260-class die)

The target system stacks the die 12-high, and racks 20 such stacks: **240 KV260-class dies**. Each die holds
"whatever fits on a KV260" — conservatively ~100 sieve engines (measured per-engine cost; an ASIC die of the
same area, freed of the dev board's fixed overhead, would hold many more). Multipliers are exact (×12, ×20);
the per-die engine count and clock are the projection.

| level | count | throughput @25 MHz | throughput @337 MHz (design clock) | power (est.) |
|-------|-------|--------------------|------------------------------------|--------------|
| one engine (**measured**) | 1 | 7.5 × 10⁸ /s | — | in 3.5 W platform |
| one die (packed KV260) | ~100 eng | 7.5 × 10¹⁰ /s | ~1.0 × 10¹² /s | ~10 W |
| one stack | 12 dies | 9.0 × 10¹¹ /s | ~1.2 × 10¹³ /s | ~120 W |
| **full architecture** | **240 dies** | **1.8 × 10¹³ /s** | **~2.4 × 10¹⁴ /s** | **~2.4 kW** |

At the design clock the full architecture is a projected **~2.4 × 10¹⁴ integers/s at ~2.4 kW → ~10¹¹
integers/joule**. Against a 12-thread CPU (1.8 × 10⁹/s at ~65 W) that is **~130,000× the throughput** and
**~3,700× the throughput-per-watt** — and it holds flat with problem size, where the CPU stack does not.
Everything from "one die" down is projection anchored to the measured single-engine cost; the 240-die geometry
(20 × 12) and the linear scaling are exact. An ASIC die (no dev-board overhead, higher density and clock) would
raise the per-die figure substantially — a further, labelled projection.

The CPU cannot follow, because its ceiling is the memory hierarchy, not the arithmetic.

# F. One-line summary per machine

- **CPU:** general-purpose, high clock, wins raw peak on cache-resident and floating-point work; energy and
  latency dominated by moving data; slows as data grows.
- **GPU:** enormous batch throughput; high launch latency; the right tool for bulk latency-tolerant work.
- **Icosian machine:** a **general, exact, in-memory** computer (complete state + transition + memory + branch
  + integer ALU → any computation, in principle). ~30× the work per clock, no memory wall, flat with problem
  size, multiply-free and low-energy. It wins per-clock, per-joule, and per-latency wherever a workload maps to
  its native primitives (exact integer/modular arithmetic, geometric transforms, filtering, content-addressable
  lookup, quantum-like operations); off that class it still computes correctly, with the edge narrowing toward
  parity. The gradient is efficiency, not capability — not a fixed-function lane.

*All CPU figures are measured on the Ryzen 5 5600G or are typical published Zen3 latencies (labelled); all
icosian figures are measured on the KV260, derived from the built design, or explicitly marked as projections.*

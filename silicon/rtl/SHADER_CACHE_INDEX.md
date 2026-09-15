% Shader-cache index on the icosian machine — fingerprint + content-addressable probe
% Icosian Lattice Computer · KV260 / xck26   (vs Ryzen 5 5600G, RTX 3060)
% 150131Z SEP 26

# What fits, and what doesn't

A shader cache is three things: (1) a **key** = fingerprint of shader IR + pipeline state, (2) an
**associative lookup** key→entry, (3) **storage** of variable-size compiled binaries. The icosian machine is a
strong fit for (1) and (2) and a poor fit for (3): the compiled blobs belong in DDR; the machine is the fast,
low-power, **deterministic-latency index** in front of it. This is the honest scope — it is not a blob store.

# Fingerprint — carrier-native tick-hash (built, bit-exact, native)

`tick_hash_core.sv`: two chiral lanes (a=left, b=right), inject→tick-rotate→chiral-couple→fold-every-15, then
3 finalization rounds. **Multiply-free** (xor/add/rotate + fold).

- **Quality** (`shader_cache_model.py`, 300k synthetic shader keys): avalanche **0.502** (ideal 0.5; beats
  FNV-1a's 0.470); bucket distribution **identical to FNV-1a and the birthday ideal** (2²⁰: 260,891 used vs
  ideal 260,901, max depth 5, 13.0% colliding). A usable cache-key hash.
- **RTL**: bit-exact to the model on golden vectors; OOC synth **429 LUT (0.37%), 201 FF, 0 BRAM, 511.8 MHz,
  and 0 DSP** — the 0-DSP result confirms native (no multiplier/divider; only add/rotate/xor).

# Lookup — content-addressable, deterministic bounded recall

Open-addressing (linear) gives good *average* probes but an unbounded worst-case tail (max 1,058 at 0.9 load) —
that breaks determinism. **Bucketized cuckoo** (2 tables × 4) fixes it: `shader_cache_model.py` inserts 300k
keys and looks them all up — **100% correct, insert-fails 0, max_probes = 5 at 0.95 load, independent of load**.
Lookup is guaranteed ≤2 buckets → deterministic bounded latency, tying to the machine's measured **≤30-tick
bounded recall** on the dynamic memory.

# Comparison — same tick-hash, measured where possible

| system                         | hash throughput          | power        | keys/J (approx)   | lookup latency            |
|--------------------------------|--------------------------|--------------|-------------------|---------------------------|
| CPU 1 thread (measured)        | 4.01×10⁸ keys/s          | ~15 W est    | ~2.7×10⁷          | variable (cache misses)   |
| CPU 12 threads (measured)      | **1.76×10⁹ keys/s**      | ~65 W est    | ~2.7×10⁷          | variable                  |
| RTX 3060 (**not measured**, est*) | ~10¹⁰ keys/s (batch)  | 170 W        | ~6×10⁷ est        | µs kernel-launch (batch)  |
| FPGA, 1 fingerprint engine (measured OOC) | 5.75×10⁷ keys/s | (shares 3.524 W) | 1.6×10⁷      | deterministic, few ticks  |
| FPGA, ~64 engines (projected)  | ~3.7×10⁹ keys/s          | ~4.5 W       | **~8×10⁸**        | deterministic, bounded    |

\* No CUDA/OpenCL toolkit on this box, so the 3060 could not be run; the figure is a representative batch
estimate at its 170 W limit, not a measurement.

# Honest verdict

- **The FPGA does not win raw hash throughput.** One engine (5.75×10⁷/s @512 MHz) is ~7× slower than a single
  4-GHz CPU thread pipelining ARX; a 12-thread CPU (1.76×10⁹) and especially the RTX 3060 win bulk throughput
  outright. To match the CPU the FPGA needs ~30–60 parallel fingerprint engines (each 429 LUT → ~13–26 k LUT,
  which fits).
- **Where the FPGA wins, and why it matters for a shader cache:**
  1. **Deterministic bounded lookup latency** — cuckoo ≤2 buckets / ≤30-tick recall, no cache-miss or
     kernel-launch tail. For an index probed inside a real-time render/PSO path, bounded latency beats peak
     throughput.
  2. **Energy at matched throughput** — once banked, ~8×10⁸ keys/J (measured 3.5 W platform + <15 mW/engine)
     vs the CPU's ~2.7×10⁷ and the GPU's ~6×10⁷ (est): ~13–30×.
  3. **In-fabric locality** — the index lives next to the pipeline; no CPU/GPU round-trip.
- **Not yet measured:** on-silicon build (this is sim + OOC synth); GPU throughput (no CUDA here); real wall
  power of a banked index. The keys/J columns for CPU/GPU are estimates (RAPL/nvml compute not run); the FPGA
  power anchor is the measured 3.524 W.

# Artifacts

`tick_hash_core.sv` / `tb_tick_hash.sv` (fingerprint RTL, golden-vector PASS), `shader_cache_model.py`
(quality + cuckoo CAM), `bench_map.cpp` / `bench_hash_mt.c` (CPU baselines).

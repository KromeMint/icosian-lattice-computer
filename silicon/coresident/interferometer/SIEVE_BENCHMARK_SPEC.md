# Benchmark #1 — Wheel-30 Residue Sieve on the Icosian Carrier (DRAFT spec)

*14 SEP 2026. Draft for review — batch-size and one guardrail are open pending a corpus scope check.*

## Why this benchmark

A prime sieve is the honest first benchmark because it exercises the machine's native strengths on a
workload with a **clean, independent correctness oracle** (primality is checkable), and — per the compute
corpus — it lands on the model's own named-open frontier ("discrete search: factoring, primality, SAT") and
*forces* two of the corpus's top next-builds:

- **the reversible update / mark primitive** the corpus says a solver must name (C alone transports, it
  cannot mark/relax);
- **the arithmetic (WHAT) tick path** for the carried-residue counters,

while running in **fold-parity integrity mode** — which is exactly the corpus-mandated `op_FOLD` "compare
against the mirror" check, not an invented one.

**Framing (kept honest):** this is an *architecture demonstrator* — exact, compute-in-memory (no data
movement), zero-recompute recurrence, self-certifying — **not** a wall-clock speed claim against a CPU sieve.
The reported metrics are exactness, fault-detection, and ticks-per-candidate, never "beats a CPU."

## The native fit

The tick period is **30 = 2·3·5**, and the chiral phase clock factors as **left(5) × right(6=2·3)**. By CRT a
candidate's tick-phase `φ(n) = n mod 30` *is* the triple `(n mod 2, n mod 3, n mod 5)`. Therefore:

- **One tick = advance all three residues by +1, coherently and losslessly** (`C^30 = I`). Divisibility by
  2, 3, 5 is `φ mod p == 0`, read combinationally — never recomputed.
- Wheel-30 removes **73%** of candidates for free; survivors are the **8 spokes** coprime to 30:
  `{1,7,11,13,17,19,23,29}` (φ(30)=8).

This is the framework-native core. It is the entire "recurrence → persistence → parallel filter → exact
recall" chain, with the residue channels *being* the chiral left/right clocks.

## Encoding

- **Candidate → state.** Candidate `n` is a resident cell carrying: its wheel phase `φ = n mod 30`, a set of
  carried residues `c_p = n mod p` for `p ∈ P_carried`, a **mark lane** (composite flag), and an index tag.
- **Native residues (2,3,5)** are read off `φ` — no storage beyond the phase.
- **Carried residues (7,11,13,…)** are exact integer counters held in the memory substrate (`select_cpu`
  konst / radial page), advanced by the tick controller. *Honest label:* there is **no order-7 element in
  2I** (7 ∤ 120), so these are engineered persistent counters, not carrier holonomy. Wheel-30 is native;
  higher wheels are carried.

## Mechanism

1. **Seed** a window of candidates onto the resident cells (one logical candidate per cell / antipodal pair).
2. **Filter (native).** Each cell's `φ` yields divisibility-by-{2,3,5} flags combinationally. Non-spoke
   candidates are marked composite immediately.
3. **Advance (recurrence).** Ticking advances every cell's `φ` by +1 (mod 30) and every carried `c_p` by the
   corresponding increment — one tick updates the whole batch's residues with zero arithmetic on the native
   part. Stepping the window to the next range is `Δ` ticks (or one jump), and the carried counters advance
   by `Δ mod p`.
4. **Filter (carried).** `c_p == 0` marks divisibility by each carried prime.
5. **Mark = the reversible update primitive.** Composite marking is an **OR into a dedicated flag lane**, not
   an overwrite of the candidate — reversible, so it respects the no-erasure invariant (COH-1). This is the
   concrete build of the corpus's "name an update/mark operation."
6. **Recall.** Read the unmarked survivors, bit-exact.
7. **Final test.** Survivors (coprime to the full carried wheel) go to an exact primality test
   (Miller–Rabin) — **off-machine for benchmark #1** (stated, not hidden). Future: on-machine
   trial-division against the carried residues.

## Integrity mode (fold-parity) — the default for benchmark #1

Each logical candidate is stored on an **antipodal pair** `(up q, down −q)`; the invariant `up[X] == down[−X]`
is checked at every fold (tick 15) — the corpus's `op_FOLD` free parity check. Any single-node fault breaks
the invariant and is detected. This trades capacity for a per-node self-check (the capacity-vs-integrity
dial): benchmark #1 runs in integrity mode.

## Parallelism and batch size — RESOLVED

The corpus flags **per-plate parallel width > 1 as impossible** — but that is a **physics** limit: it applies
to a *coherent-null measurement* of a real physical field, where multiple simultaneous channels' amplitudes
swamp the interference null. **It does not apply to exact digital compute.** The sieve reads exact integer
residues per node (no analog null, no crosstalk), so per-plate width is unconstrained by that guardrail.

Therefore:
- **Capacity mode:** full node use = **8,640** parallel candidates (72 × 120).
- **Integrity mode (benchmark #1 default):** **4,320** mirrored logical words (72 × 120 / 2), each an
  antipodal pair with the fold-parity self-check.
- Each candidate additionally carries **× N_s radial pages** of depth for the carried-residue counters.

Batch size `B` for benchmark #1 = **4,320** (integrity mode).

## Metrics (what we actually report)

1. **Exactness** — survivor set vs ground-truth primes in the window. Requirement: **zero false negatives**
   (no prime marked composite). False positives (composites surviving because their least factor wasn't
   carried) are expected and go to the final test.
2. **Integrity** — inject single-node faults; report fold-parity catch rate (target 100% for single-node).
3. **Effort** — ticks per candidate: native residues O(1) amortized, carried primes O(|P_carried|). **No CPU
   wall-clock comparison.**

## Build plan

- **M0 — software reference** (Python): wheel-30 + carried counters + mark lane + fold-parity, bit-exact.
  Doubles as the shadow model for the RTL testbenches.
- **M1 — one-plate `sieve_top` (RTL)**: native wheel-30 flags from `φ`, `k` carried counters, the reversible
  mark lane, phase/residue readout; verilated against M0.
- **M2 — integrity mode**: antipodal pairing + fold-parity check + fault injection.
- **M3 — replicate** to 72 plates (the `chiral_mesh`/`antipode_mesh` generate idiom); run a real window,
  compare survivors to ground truth.
- **M4 — gated**: fold-in the `C^15 = −I` hardware-signing testbench (walk scan-15 vs negation), closing the
  corpus's open compute gap; on-silicon when the board returns.

## Corpus tie-in (why this is the right first benchmark)

- Builds the **reversible update/mark primitive** (corpus: "a solver must name a mixing/erase/update op").
- Exercises the **arithmetic WHAT-tick** path (carried residues) — the corpus's named capstone.
- Runs the **prescribed fold-parity** (`op_FOLD` "compare against the mirror") as the integrity layer.
- Sits on the corpus's own **open frontier** (discrete search) with an exact oracle.
- Respects the **no-erasure invariant** (mark = reversible flag lane, COH-1).

## Open items before commit

1. ~~Per-plate-width guardrail scope~~ — **RESOLVED**: it is a physics (coherent-null measurement) limit,
   not a compute limit. Batch `B` = 4,320 (integrity mode). See above.
2. Choose `P_carried` (e.g. {7,11,13} for a wheel-30030) and the window/stride.
3. Confirm the `C^15 = −I` scan-15-vs-negation testbench as the M4 signing step.
4. *(Seven Books sweep landed.)* The corpus's word for persistence is **"standing / retention"** (not
   "memory"): the store's persistence claim maps to the standing-lag tier, and mass = "12 × the Galois-mean
   retention fraction" (R40) — a persistent/undrained standing excess. The singlet has **τ = ∞** (the
   conserved register that never drains) — the natural home for a sieve's *survivor* lane. No conflict with
   the spec; it sharpens the persistence vocabulary.

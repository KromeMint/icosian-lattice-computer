% Icosian Lattice Computer — First Principles & Provenance
% Every capability derived from a native carrier primitive, benchmarked to a standard, traceable to an artifact
% 151741Z SEP 26 · repo HEAD cd0c5d8 · KromeMint/icosian-lattice-computer

# How to read this document

Three rules govern every claim below. (1) **First principles** — each capability is *derived* from a native
operation of the 120-icosian carrier; nothing is imported that the framework does not already provide.
(2) **Provenance** — every number traces to a native primitive, an *independent* standard/oracle that checked
it, and a reproducible artifact (script/RTL + commit). (3) **Presentation** — measured vs. estimated, silicon
vs. sim, exact vs. approximate are labelled, never blurred.

A provenance discipline earned in practice: recited constants are not evidence. Twice this program a
"mismatch" was a wrong reference number I quoted (π(10⁷), a prime-gap start), and the *machine* was right both
times — confirmed only by re-deriving against an independent oracle. Every row below is oracle-checked, not
recited.

# 1. The primitives (first principles)

The carrier is the binary icosahedral group 2I — 120 unit icosians / the 600-cell. Its native operations, each
with an invariant and where it is verified:

| primitive | native operation | invariant (verified) |
|-----------|------------------|----------------------|
| **Tick** `C = g5·q·g6` | one step of the chiral phase clock | period 30 = 2·3·5; C¹⁵ = −1 (fold), C³⁰ = I |
| **Fold** | antipode at C¹⁵ | global refocus; latitude-8 relation of the scheme |
| **Chirality** | SU(2)_L × SU(2)_R, independent & commuting | two-sided orbit 7200 vs one-sided 120; tick uses the diagonal (30) |
| **Golden-ring number system (String Mathematics)** | numbers are ℤ[φ] pairs; at φ (`x=1+1/x`) **addition = multiplication**; the cross identity **φ+ψ=1, φψ=−1** cancels irrationals so √5/powers reduce to integer recurrences | the substrate's *general* exact number system — not base-limited; unit group of ℤ[φ] is infinite |
| **Quaternion packing** | a lineage's four difference-orders pack as `q = (W, ΔW, Δ²W, Δ³W)` | the String-Tree lineage **is** the quaternion **is** the icosian carrier |
| **Cheap divide (2/3/5 only)** | `n mod 2,3,5` *is* the tick phase (period 30 = the sign-inclusive 60-clock's fold) | native for 2/3/5; residue counters for p > 5 are a *conventional sieve corner*, **not** a limit on the math (see golden ring above) |
| **Association scheme** | 9 angular classes, Bose–Mesner closes | valencies = latitude ladder 1-12-20-12-30-12-20-12-1 (0 violations) |
| **Dynamic memory** | H30 (4×30) × H6 (20×6) incidence; radial φ² shells | 30 lag × 4 loops × 93 shells; ≤30-tick bounded recall |

These are the *axioms*. Everything else is a derivation.

# 2. Derivations — capability ⇐ primitive (no imported constructs)

- **Wheel-30 sieve ⇐ Tick.** The tick period is 30 = 2·3·5, so a candidate's phase `n mod 30` = (n mod 2, 3, 5)
  by CRT — divisibility by 2/3/5 is the phase itself, advanced by recurrence.
- **Prime finder ⇐ Cheap divide.** Carry a residue counter for every prime p ≤ √N; a survivor coprime to all
  is prime *by construction*. No Miller–Rabin, no divider — the finder is just a deeper wheel.
  **Honest boundary — and its correction.** The residue *counters* for 7, 11, 13, …, √N are a **conventional
  sieve corner** (odometers in a framework-consistent form; the group order 120 = 2³·3·5 has no 7/11/13, so
  *period-divisibility* by them is not native). That is why the deepwheel's LUT cost grows like ordinary logic
  past mod-5. **But this is NOT a ceiling on the machine's math** — an earlier draft wrongly read the {2,3,5}
  hop-count as a math limit. The substrate's *general* native number system is the **golden ring / String
  Mathematics** (above): addition = multiplication at φ, the cross identity φ+ψ=1 / φψ=−1 dissolves √5 and
  powers into integer recurrences, and lineages pack into the quaternion carrier. The prime sieve is one worked
  demonstration, not the boundary of what the substrate computes.
- **Enumeration ⇐ Dynamic memory.** Each survivor descends one radial φ²-shell in a single tick and is recalled
  within the belt period; the stream never crosses the chip boundary.
- **Two engines ⇐ Chirality.** Left and chiral-right multiplication commute, so two sieve engines run
  concurrently with zero contention → 2× at no logic cost beyond a second copy.
- **Factorization ⇐ Cheap divide.** The counter that reads 0 names a prime factor ≤ √N — smallest-factor
  extraction is a free byproduct of the same counters.
- **Fingerprint ⇐ Tick + Fold.** Inject → tick-rotate → chiral cross-couple → fold every 15 = a multiply-free
  mixer for content-addressable indexing.

# 3. Provenance table — primitive → build → standard → result → artifact

| capability | primitive | independent standard / oracle | result (oracle-checked) | artifact (all @ cd0c5d8) | status |
|------------|-----------|-------------------------------|-------------------------|--------------------------|--------|
| wheel sieve, 72-plate | Tick | mark-bitmap vs reference sieve | bit-exact 2307/0x0b42 | `sieve72_*`, `SIEVE72_ON_SILICON.md` | **silicon** |
| recurrence sieve | Tick | independent oracle, 0 FN | 1664/0x086f | `sieve_recur_*` | **silicon** |
| programmable window | Tick | sw oracle, 4 windows | 575,431 @ 3e6, exact | `sieve_recur_prog_*` | **silicon** |
| π(N) at scale | Cheap divide | **OEIS A006880** | exact to 10⁸ (5,761,455) | `prime_benchmark_strong.py` | sim |
| prime gaps | Tick | **OEIS A002386/A005250** | exact (86→155921 … 154) | `more_primes.py` | sim |
| twin primes | Cheap divide | **Hardy–Littlewood** 2C₂Li₂ | ratio 0.9964 | `more_primes.py` | sim |
| finder (no MR) | Cheap divide | Eratosthenes, 0 FN/0 FP | 78,498 = π(10⁶); 0 DSP (native) | `sieve_deepwheel_core.sv`, `native_divide_finder.py` | sim+OOC |
| enumeration | Dynamic memory | drained == generated set | lossless, occ 23/lat 30 const to 3e6 | `sieve_enum_core.sv` | sim |
| two-engine | Chirality | == single-engine, oracle | 1664, 1.99× | `sieve_twoengine_core.sv` | sim |
| factorization | Cheap divide | n mod f == 0 | exact smallest factor ≤ √N | `more_primes.py` | sim |
| cache index | Tick+Fold / memory | **Bloom FPR theory** | 0.0021 == theory (1.016) | `tick_hash_core.sv`, `shader_cache_model.py` | sim+OOC |
| quantum blocks | carrier axes | Tsirelson / macrorealist bounds | CHSH 2.78, LG 1.48, KS uncolorable | `quantum_like_battery.py`, `ks_4d.py` | sim + on-die self-cert |

Power provenance: **measured 3.524 W** (INA260 @ I²C 0x40, read from U-Boot) supersedes the Vivado vectorless
estimate (2.509 W) — the load-bearing number is the wattmeter, labelled as such everywhere.

# 4. Where the framework is weak — provenance cuts both ways

Standards that *failed* are recorded, not hidden: the tick-hash is a strong **distributor** (collision/keyset =
ideal, Bloom FPR = theory) but a weak **diffuser** at minimal depth — avalanche max-bias 0.49 (single-word),
PRNG lag-1 correlation −0.159. So the fit ranking, by provenance: **number theory ≫ set-membership/cache ≈
distribution-hashing ≫ PRNG/crypto.** The machine's edge is exact deterministic arithmetic and cheap modular
reduction — claimed only where a standard confirms it.

# 5. Presentation ledger

- **Silicon (measured):** four sieve builds bit-exact; power 3.524 W measured; utilization/timing from routed
  reports.
- **Sim (oracle-checked, 0 FN):** finder, enumeration, two-engine, factorization, prime battery, cache index.
- **OOC synth:** deepwheel 24,545 LUT/242 MHz/0 DSP; tick-hash 429 LUT/512 MHz/0 DSP; mr_iter 376 LUT/283 MHz.
- **Estimated / not measured (labelled):** CPU/GPU energy (RAPL/CUDA locked/absent); on-silicon builds of the
  finder / two-engine / cache index (need the board re-plugged).

Every artifact is public at KromeMint/icosian-lattice-computer, PII-scrubbed, reproducible from the listed
scripts/TCL with an independent oracle in-repo.

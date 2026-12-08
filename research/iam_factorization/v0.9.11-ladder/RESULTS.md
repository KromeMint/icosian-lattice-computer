# Wide budget restoration and conditional recovery — 2026-12-08

No short wall-clock cutoff was imposed in these replays. The two
formerly time-limited nominally fresh samples are already disclosed,
so both are known-input replays using the unchanged v0.9.10 cached
kernel. The two other abandoned known-control runs in v0.9.10 were
not rerun at full width in this checkpoint. No claim is made for them.

## Full original caps restored

Envelope W=65536, both axes 16384, all 21 pair classes in existing order.
Each input completed 5,637,144,576 logical coordinate pairs, no nonunit
rows, no proper factor. Timings are elapsed solver times.

| Input | Bits | Status | Time (s) |
|---|---:|---|---:|
| 7349401334218116211795525822343032635651467 | 143 | UNKNOWN | 111.188 |
| 3070402697878552311613081424654254992372592867537976454811 | 191 | UNKNOWN | 138.078 |

Raw results full143.json/full191.json; logs record each completed pair.

## Separate post-run diagnosis

For 143 bits, 42/63 embedding pairs have exact base order certificates.
The smallest certified exact relation index is 2732680405303, unchanged
across W=65536,262144,1048576. At axis 16384, 42/63 embedding pairs
are excluded by necessary coordinate divisibilities; others are not
excluded by those bounds (not a prediction of a collision).
For 191 bits, 51/84 embedding pairs have exact base order certificates;
the smallest exact index contracts from 763476243770916036516803
to 7333572610592141129 at W=262144, unchanged at W=1048576.
At axis 16384, 46/84 are excluded by necessary divisibilities.
All 27 prime roots used in the rank proofs certified, via 76 recursive
Pocklington/trial division certificates independently verified by
integer arithmetic. Incomplete rank bounds remain explicitly incomplete.

On the 143-bit case, seven eligible exact prime-order split-field
pair/embedding combinations underwent a known-prime-field discrete
log diagnostic and exact shortest signed lattice-vector enumeration.
The shortest among these seven was pair 3, radius 466427, coordinates
(276890,466427); this is not a global shortest claim over all pairs.
Independent full quaternion witness computed the proper exact GCD at
those disclosed coordinates.

## Conditional search recovery

Given the separate diagnosis, select pair 3, envelope W=65536,
axis cap 524288 (next power of two above the diagnosed radius).
Pass only N, pair number, and budgets to the existing solver; the
diagnostic's p,q, embedding, logarithm, and collision coordinates are
not available to its code. No duration limit. The wrapper only selects
the carrier and exposes width-by-width progress; same exact fold as
v0.9.10 with unchanged row/refinement rules.

**FACTOR**, 216.495141 s elapsed, pair 3, i=276890, j=466427:

    N=7349401334218116211795525822343032635651467
    p=2661505721963383440781
    q=2761369729010572486007

All prior stages through width 262144 certified, 68,719,476,736
logical coordinate pairs in that completed square. The solver then
found a proper GCD in the 524288 expansion, i.e. the outer square was
not exhausted. One nonunit row, 204283 refinement checks, no aliases,
1325464 folded row evaluations total. Last completed-stage peak RSS
1894320 KiB; final recovery-stage peak was not recorded.

Independent full quaternion powering and integer gcd verified the exact
indices and recovered factors. Both factors have recursive primality
certificates. This is **conditional selected-arm factor recovery**,
not a fresh blind trial, not a recovery without factor-informed
choice of arm/width, and not a polynomial-time factoring claim.
The 191-bit case remains unresolved; rank audit's sufficient radius
is not a lower bound, and no larger 191-bit search was executed.

## Reproduction

Use previous v0.9.10-lift directory as sibling; run its cached_lift.py
with N --lift-width 65536 --max-width 16384 --progress for each full
replay. For the conditional reconstruction, run:

    python selected_replay.py 7349401334218116211795525822343032635651467 --pair 3 --lift-width 65536 --max-width 524288

The audit scripts deliberately read disclosed factor truth from the
earlier witness manifest. Run reassemble.py to recreate byte-identical
combined diagnostic logs from published ordered shards; see hashes in
diagnostic*_manifest.json. The diagnostic scripts need SymPy; the
folded solver does not access SymPy factoring or prime truth. The
separate known-factor discrete log diagnostic allocates ~1.65M entries.

Next scientific target: select and contract the relation lattice using
public geometry only, without the disclosed rank audit. Larger
blind coverage is not guaranteed by this conditional recovery.

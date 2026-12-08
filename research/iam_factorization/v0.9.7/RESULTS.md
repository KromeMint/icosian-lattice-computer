# v0.9.7 results — recursive geometry, exact class compression, on-demand replay

## Provenance

Prior frozen checkpoint v0.9.6: 8da097ba220ffe1ec864628cd62c9ea5364ad78b.
Preregistration commit: 8e6324fe477e683325795ea36d90c645f1fed314.
The preregistered source and inputs are untouched; sha256sum -c
preregistration.sha256 passes. The public solver gets N and fixed budgets only.
Witness seed and factors released after the preregistered trials completed.
The post-run lazy and optimized scalar replays are distinct exploratory controls.

## Verification

31900 class-transport GCD comparisons; 3886 ledger/first-closure comparisons;
416 full alias events, of which 375 had certified permanent retirement.
800 streaming-power comparisons (post-run optimization).
Post-run independent SymPy factor/rank audit regenerated all 102 inputs
from the committed seed and checked 500 small outcomes (400 preregistered
plus 100 replayed), every reported factor witness, wide ledger prefixes,
and exact expected coverage for all tested arms. On-demand replay wide
factor witness independently checked. No earlier solver code changed.
An initial post-run regenerate assertion compared Python tuples with
JSON lists; canonical JSON comparison corrected this serialization mismatch,
and the regenerated witness digest and every audit subsequently passed.

## Fresh 100 input sweep

Random distinct balanced 32-bit prime products (63–64 bits); all five
p-1,p+1,q-1,q+1,q-p largest prime factors >2048; no rank-based selection.
W=1024, fold width=128, per-arm gap cap=32768.
Scalar comparison at cap=262144 (8x individual arm cap).
These are numerical caps, not equal CPU time or equal operation counts.

| Schedule | Proper factor | Unknown | Sum of engine seconds | Modeled fold work |
|---|---:|---:|---:|---:|
| Cycle all 8 | 43 | 57 | 3.168871 | 551422 |
| Terminal all 8 | 43 | 57 | 2.153420 | 341760 |
| Terminal original 6 | 43 | 57 | 1.644009 | 266880 |
| Terminal scalar 8B | 53 | 47 | 0.971543 | 422400 |
| Lazy terminal all (replay) | 43 | 57 | 1.957969 | 341760 |

The 43 factor cases are identical for the four geometric/hybrid schedules.
Cycle vs larger-cap scalar: 32 both, 11 geometry only, 21 scalar only,
36 neither. Retrospective union 64/100, not a timed combined policy.
The extra classes do not increase coverage on this batch. Terminal dominance
explains the lack of coverage benefit from early repeated folds.
Scalar remains faster on the small batch and finds more inputs.

## Wide preregistered tests and replay

| Input | W | Per-arm B | Cyclic all result / seconds | Scalar 8B result / seconds |
|---|---:|---:|---|---|
| Fresh 111-bit | 262144 | 4294967296 | Unknown / 20.087868 | Factor / 5.685948 |
| Fresh 128-bit | 524288 | 17179869184 | Factor / 46.815681 | Factor / 16.450171 |
| Known 127-bit | 524288 | 17179869184 | Unknown / 54.738719 | Unknown / 21.022460 |

Fresh 111-bit N=2119738290942993605718772313280847
=36682913441420023 * 57785439924995689.
Golden first residual 8747706757 exceeds geometry's per-arm cap but
is inside larger scalar cap. All eight geometric residual minima exceed
per-arm cap. The cycle solver did not factor it.

Fresh 128-bit N=188698932268577943047676660021877761943
=13330782954726666937 * 14155127490217772239.
D=2 first closure 2577500867; golden first closure 39479492473.
Both are exact and independently verified; geometry recovers the
other prime factor. The geometry closure index is 15.3169x smaller.
The 64-bit primes were accepted only for all five roughness quantities
having largest prime factors >4194304. Scalar baseline received 8B.

Known 127-bit N=108983444989636181744059615669136345819 remains
unresolved at all these caps. Every arm's minimum residual is
269897809518089, far beyond the capped scans. This does not establish
that the input cannot be factored; previous larger-cap attempts were
also unresolved.

## On-demand post-run improvement

The original cyclic wide 128-bit run had 22.395 s in lifts and 17.817 s
in folds; other time includes verification, state setup and scheduling.
Avoid repeated giant exponent shifts with exact binary streaming and
advance each plane only when requested, lifting through the same width
stages and then making one terminal fold.

| 128-bit known replay | Seconds | Folds | Modeled fold work |
|---|---:|---:|---:|
| Original cycle | 46.815681 | 26 | 2562434 |
| Original scalar 8B | 16.450171 | 1 | 2228224 |
| Lazy terminal + stream geometry | 8.554036 | 2 | 786432 |
| Matched stream scalar 8B | 8.399190 | 1 | 2228224 |

The 5.47x improvement vs cyclic is on the same input; not a new blind
success. The matched streaming scalar is slightly faster, so no
geometry runtime advantage is established even on this replay.
The model counts coordinate work, not exact arithmetic complexity,
and omits lift and verification work. No hardware acceleration or
general polynomial-time factoring claim.

## Recommendation

Retain terminal on-demand as the next starting point. Repeated
preterminal folds are unnecessary for coverage with exact alias stripping.
Test fresh random samples, with matched streaming scalar and measured
time budgets, to assess whether a geometry-guided schedule can turn
distinct closure families into an actual runtime advantage.

# Native service-family closure and comparative recognition

Copyright (c) 2026 KromeMint. All rights reserved. See repository LICENSE.

**Status:** exact finite-group derivation and independent Python verification.
The additional service selections are proposed transport controls, not implemented
or hardware-timed RTL. All displayed vertex labels are **one-based** (ROM
indices plus one).

## Inputs and reproducibility

The verifier reads the existing `analysis/machine_init.hex` and
`interferometer/rom_tick.hex`. It uses doubled interleaved golden coefficients
for exact Hamilton quaternion multiplication with phi^2 = phi + 1. It derives
all 14,400 products, the clock, the service elements, the five tetrahedral
subgroups and their five left cosets apiece. SHA-256 input fingerprints,
all twenty bridge vertex lists, and all port addresses are in the JSON report.

From the repository root:

```sh
python3 silicon/coresident/analysis/verify_service_bridge_families.py --check
```

To regenerate the JSON evidence after an intentional input change, use
`--write`. The checker rejects changes to the asserted results and requires
assertions enabled (do not use Python's `-O`).

## Derivation: the ten H6 intersections

Write the 120-element binary icosahedral carrier as G. Let W be its rational
binary tetrahedral subgroup (H24); conjugate W inside G to recover five
distinct H24 subgroups. Each gives five left cosets, with the W cosets
designated the working partition. The twenty remaining cosets are bridges.
Among the 300 pairs of the resulting 25 supports, 100 are disjoint and
200 share six vertices. Every bridge intersects four working cells in
six-vertex ports and omits the fifth.

Each of the ten distinct pairs of H24 subgroups intersects in a cyclic H6
subgroup, with two mutually inverse order-six generators. The H6 intersection
graph on the five subgroup families is K5.

From the actual committed tick permutation C, recover the unique decomposition
with an order-five left factor and an order-six right factor:

    C(x) = g_2 x g_88
    ord(g_2) = 5, ord(g_88) = 6
    C^15 = -I, C^30 = I.

Let R_h(x) = x h. In the frame co-moving with C, a selected service action is

    S_h(t) = C^(-t) R_h C^t = R_(g_88^t h g_88^(-t)).

The ten H6 intersections, treating inverse generators as the same subgroup,
have conjugation orbit sizes **3 + 3 + 3 + 1**. Their representatives are:

| Seed | Phase 0 | Phase 1 | Phase 2 | Family intersections |
|---:|---:|---:|---:|---|
| 105 | 105 | 106 | 103 | W-B, B-D, W-D |
| 93 | 93 | 98 | 94 | W-A, A-B, A-D |
| 91 | 91 | 95 | 96 | W-C, B-C, C-D |
| 88 | 88 | 88 | 88 | A-C at every phase |

The family letters are local labels defined by the verifier's ascending-ROM
enumeration, not new canonical names for the mathematical subgroups. The
exact seed quaternions are

    g_105 = (1 + i + j + k)/2
    g_93  = (1 - i + j + k)/2
    g_91  = (1 - i - j + k)/2
    g_88  = (1 - phi i + (1 - phi) k)/2.

The original rotating seed activates W, B and D (5 working and 10 bridge
cells). Seeds 93 and 91 activate A and C, respectively. The stationary
intersection 88 is the right factor of C itself; it is not an independent
rotating orbit. Within strict bridge confinement, adding either of the two
new rotating seeds alone recovers only 15 of 20 fully traversable bridges;
adding 88 alone leaves 10 fully traversable.

## Exact route census

A simulated routing tick permits one selected right service action, its
inverse, or wait, followed by C. Co-moving vertices must stay in the chosen
bridge. The time-expanded state is (vertex, phase mod 3). All phases of the
actual 30-tick ROM are independently replay-checked for all four seeds,
both service directions, and every vertex: 28,800 checks.

| Configuration | Fully traversable bridges | Internal directed vertex/phase cases | Directed bridge-port cases | Best route to another working cell, mean/max ticks |
|---|---:|---:|---:|---:|
| 105 | 10/20 | 16,560/33,120 | 2,160/4,320 | 2.75 / 5 |
| 105, 93, 91 | 20/20 | 33,120/33,120 | 4,320/4,320 | 1.583333 / 3 |
| 105, 93, 91, 88 | 20/20 | 33,120/33,120 | 4,320/4,320 | 1.166667 / 2 |

In the two fully enabled configurations, all 1,440 directed source-vertex,
phase, and destination-working-cell conditions have exactly three distinct
bridge choices. Losing any two bridge supports therefore does not destroy
reachability under these modeled selection rules. This is a graph result,
not a fault-tolerant hardware implementation.

## Ternary redistribution through an H6 port

Applying a common service sequence to the full six-vertex interface cannot
move it intact to another port. For each of the 80 interfaces in the
fully enabled configuration, its orbit consists of four disjoint
six-vertex sets partitioning its bridge. The original set occupies one
port. Each of the remaining three sets has exactly one antipodal pair in
each of the other three occupied ports:

    24 = 6 + 6 + 6 + 6.

All 240 displaced configurations satisfy this criterion; no intact
other-port arrival exists. This redistributes the original three pairs
without copying data. Independent simultaneous comparisons, acknowledgements,
and payload serialization have not yet been implemented.

## Comparative recognition workload

Use N = 11,311,427, A = ceil(sqrt(N)) = 3364, and up to 2048 candidates
per stream. The three scalar comparative candidates are

    F(t) = (A+t)^2 - N
    I(t) = (A-1-t)^2 - N, A-1-t > 0
    O(t) = (A+t)^2 + N.

These labels denote test streams; they do not establish an exact identification
of the scalar inverse/orthogonal streams with all canonical native carrier
operators. The factor base is the fifteen primes through 47 plus sign parity.
Trial division collects 21 smooth comparison relations (4 F, 10 I, 7 O).

For each signed square-free kernel D, retain a projective pair (X,U)
satisfying X^2 = D U^2 (mod N). Composition of two states uses XOR parity
and c = product of shared positive prime factors:

    D' = D1 D2 / c^2
    X' = X1 X2 mod N
    U' = c U1 U2 mod N.

Sign is part of the kernel, not a positive prime in c. On equal kernels,
the two cross-products X1 U2 and X2 U1 agree in square modulo N. Retain
one resident per kernel; discard arrivals with cross-products equal up to
sign. An inequivalent arrival yields factors by the gcd of the sum and
difference. U is a unit modulo N for this factor base and test modulus.

The five local signature directories cover 3,3,3,3,4 parity coordinates.
A deterministic breadth-first translation of one resident by one source
relation visits the directories sequentially, keeping one projective
state per complete signature. The first nontrivial collision involves
the same six relations in every run:

    I:3333, I:3314, O:3755
    F:3373, O:4385, O:4658

and returns 1423 x 7949 = 11,311,427 after 1,717 translations with 544 resident
states. Exhaustively replay all 120 directory orders for each service
configuration, including return transport to the first working cell and
one modeled tick per local directory operation.

| Service configuration | Successful orders | Best routing ticks | Local ticks | Best total ticks | Worst total ticks |
|---|---:|---:|---:|---:|---:|
| Original | 120/120 | 23,618 | 8,590 | 32,208 | 36,078 |
| Three rotating seeds | 120/120 | 17,177 | 8,590 | 25,767 | 25,767 |
| Including stationary seed | 120/120 | 10,736 | 8,590 | 19,326 | 20,617 |

These counts use the same independent Python route tie-breaker in all three
configurations. Earlier exploratory route choices produced different
serial trace timings; the exact reachability census is unchanged.
The complete service selection reduces best modeled control-routing
ticks by 40.0% end to end on this workload, without changing the
recognition arithmetic. It reduces transport alone by 54.5%.

## Boundaries and next target

The tests verify the mathematical permutations and a sequential control-token
routing simulation on existing carrier data. They do not map the projective
payload or directory storage to physical lanes, measure multi-token contention,
include relation-generation/arithmetical latency, establish a factoring
complexity improvement, or constitute a silicon speed benchmark. The
recognition algorithm can still occupy an exponential number of signatures
as rank grows. No existing RTL or committed ROM is modified.

The next target is to use the verified ternary interface orbit for concurrent
comparison of local signature fragments, with an explicit shared-witness
protocol so a local match cannot masquerade as a global one.

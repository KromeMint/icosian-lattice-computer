% The Fiber–Loop Incidence Grammar of the 120-Icosian Carrier
% Icosian Lattice Computer · HCS HORIZON · Lt. Edith Tally (RES-COMP)
% 120945Z SEP 26

# What this document is

While auditing the co-resident CROSS result, one honest wrinkle — 8 of 120 vertices coming off the
arithmetic engine at a different golden-field scale — turned out to be the **Q8 seam** (the pure-integer
quaternions ±1,±i,±j,±k, the Galois-fixed points of the fold). Chasing that seam through the carrier's
symmetry produced a clean, compact **wiring grammar**: the incidence between the carrier's two
transverse loop systems. This is that grammar, with every number reproducible from
`fiber_incidence.py` and `machine_init.hex`.

**Bottom line up front:** the 20 fiber-channels of the carrier come in exactly **three** wiring types,
the two arithmetic seams are **pattern-disjoint** (they never share a channel type), and the
"untouched" fibers are precisely the **connective tissue** that couples the two seams. And the reduced
pattern (three classes, counts 2/6/12) is **invariant across all 480 valid ticks** — a tick-independent
equitable partition of the carrier, not an artifact of one tick. That is a scale-up wiring rule sitting
in the geometry.

# Two transverse loop systems

The 120-vertex carrier (the binary icosahedral group 2I / the 600-cell) carries two natural loop
systems, and they run at right angles to each other:

- **H30 — the equatorial system.** The tick `C = g5·q·g6` is a Coxeter element of H4, whose Coxeter
  number is 30. Its orbits are **4 loops of 30**. This is where computation runs (C¹⁵ = −I, C³⁰ = +I).
- **H6 — the fiber system.** Left-multiplication by g6 (order 6) gives the Hopf fibration: **20 fibers
  of 6** (120 = 20 × 6). (There is also an H5 system: left-mult by g5, order 5 → 24 fibers of 5.)

They are **transverse**, exactly as a fibration should be: of the 20 fibers, 12 cross three tick-loops,
6 cross two, and only 2 lie inside a single loop. A fiber is a thread that pierces the equatorial
belts; it is not flat within one.

# The three seams

Sort the 120 vertices by how much golden field they carry:

- **Q8 (8):** the pure-integer axis units {±1, ±i, ±j, ±k}. These are the Galois-fixed points
  (`a+bφ` fixed by σ:φ↦1−φ iff b=0). They are the **integer seam**, and they sit in 4 of the 20 fibers.
- **half-units (16):** the half-integer Hurwitz units (±1±i±j±k)/2 — still φ-free, filling 8 fibers.
  (Q8 + half = the 24 Hurwitz units, which split **6-6-6-6** perfectly across the four tick-loops.)
- **φ-rich (96):** the remaining icosians with a genuine golden-field component — the other 8 fibers.

# The incidence matrix (20 fibers × 4 loops)

`M[fiber][loop]` = how many of a fiber's 6 nodes land in each tick-loop. Rows sum to 6; columns sum
to 30. Grouped by seam type:

```
 L0 L1 L2 L3   type   fiber nodes
  6  0  0  0   Q8     [0, 13, 32, 87, 106, 119]      <- service loop (all in loop 0)
  4  2  0  0   Q8     [2, 12, 45, 74, 107, 117]
  0  0  2  4   Q8     [37, 38, 59, 60, 81, 82]
  0  0  0  6   Q8     [55, 57, 58, 61, 62, 64]        <- service loop (all in loop 3)
  2  2  2  0   half   [4, 30, 33, 86, 89, 115]
  2  2  2  0   half   [5, 28, 35, 84, 91, 114]
  2  2  2  0   half   [6, 15, 42, 77, 104, 113]
  2  2  2  0   half   [9, 17, 43, 76, 102, 110]
  0  2  2  2   half   [16, 24, 50, 69, 95, 103]
  0  2  2  2   half   [18, 26, 47, 72, 93, 101]
  0  2  2  2   half   [20, 29, 49, 70, 90, 99]
  0  2  2  2   half   [23, 27, 52, 67, 92, 96]
  4  2  0  0   phi    [1, 10, 46, 73, 109, 118]
  4  2  0  0   phi    [3, 11, 48, 71, 108, 116]
  2  2  2  0   phi    [7, 31, 34, 85, 88, 112]
  2  2  2  0   phi    [8, 14, 44, 75, 105, 111]
  0  2  2  2   phi    [19, 22, 54, 65, 97, 100]
  0  2  2  2   phi    [21, 25, 56, 63, 94, 98]
  0  0  2  4   phi    [36, 40, 51, 68, 79, 83]
  0  0  2  4   phi    [39, 41, 53, 66, 78, 80]

column sums: 30  30  30  30
```

# The grammar — three patterns, and they are type-disjoint

Out of all the ways 20 fibers could distribute over 4 loops, **only three row-patterns occur**:

| Pattern (sorted) | Name | # loops | Count | Q8 | half | φ |
|---|---|---|---|---|---|---|
| (6,0,0,0) | **service loop** | 1 | 2 | 2 | 0 | 0 |
| (4,2,0,0) | **short bridge** | 2 | 6 | 2 | 0 | 4 |
| (2,2,2,0) | **even bridge** | 3 | 12 | 0 | 8 | 4 |

Each seam type has a **disjoint signature**:

- **Q8** → only `service loop` and `short bridge`. **Never** the even bridge.
- **half-units** → **only** the `even bridge`, all 8, perfectly uniform (2-2-2 across three loops).
- **φ-rich** → only `short bridge` and `even bridge`. **Never** a service loop.

So **Q8 and the half-units never share a wiring type** — the two seams are pattern-orthogonal. And the
φ-rich fibers are exactly the **connective tissue**: they share the short bridge with Q8 and the even
bridge with the half-units, bridging the two seam classes that otherwise never touch.

# The two service loops

The only fibers that lie flat inside a single equatorial loop — the **H6 fiber service loops** — are
Q8-exclusive, and each is anchored by one Q8 antipodal pair:

```
service loop A:  [0, 13, 32, 87, 106, 119]   in loop 0   — carries {+1, -1}  (the real axis; g6 = node 87 lives here)
service loop B:  [55, 57, 58, 61, 62, 64]     in loop 3   — carries {+j, -j}
```

Both sit in the seam-bearing plate (the k-pair of loops {0,3}); the pure-φ plate {1,2} has **no**
service loop of its own — it is reached only across the bridge fibers. The seam owns the service loops;
the far plate is served through the fabric.

# Invariance — the grammar is an equitable partition of the carrier

Is this grammar an artifact of the one tick we happen to use, or intrinsic to the carrier? We tested
it against the whole group action: **every** valid tick pair (g5 order 5, g6 order 6 giving 4 loops of
30 with C¹⁵ = antipode) — there are **480** of them — recomputing the incidence grammar each time
(`grammar_invariance.py`).

The result separates cleanly into an invariant and a variant:

- **Invariant (all 480 ticks):** the three incidence patterns and their counts are the **same every
  time** — `(6,0,0,0)×2`, `(4,2,0,0)×6`, `(2,2,2,0)×12`. The reduced pattern does **not** depend on
  the tick. So the fiber system relative to the loop system is a **tick-invariant equitable partition**
  of the carrier — three classes with fixed sizes 2 / 6 / 12. That is genuine structural invariance,
  the association-scheme-flavoured skeleton we were after.
- **Variant (the seam colouring):** how the seam types (Q8 / half / φ) paint those three classes splits
  **288 vs 192**. In 288 ticks (60%) the colouring is our clean one — Q8 = 2 service + 2 short-bridge,
  half = 8 even-bridge, **Q8 disjoint from half**. In the other 192 (40%) the colouring differs (Q8 =
  1 service + 3 even-bridge). Our tick lands in the clean class because our fiber generator g6 (node
  87) sits *inside* a Q8 service loop.

So: **the equitable partition is intrinsic and tick-invariant; the clean seam-disjoint colouring is a
property of our particular Q8-aligned tick.** The skeleton belongs to the carrier; the clean paint job
belongs to our tick.

Honest ceiling on the term: this is an **invariant equitable partition** — necessary and strongly
suggestive of an association scheme, but not the whole of one. A full association scheme additionally
needs the relation algebra to close (constant intersection numbers). We tested exactly that — see next.

# The carrier is a 9-class association scheme

Partition the ordered pairs (x,y) of the 120 vertices by the inner product ⟨x,y⟩ (angular distance).
There are **9 distinct values**, and their relation adjacency matrices satisfy the Bose-Mesner closure
`A_i·A_j = Σ_k p^k_{ij} A_k` with **constant intersection numbers p^k_{ij}** — verified with **zero
violations** (`assoc_scheme_test.py`). So the carrier is a **9-class symmetric association scheme**,
not merely an equitable partition. The relation algebra closes.

The valencies are the framework's own **latitude ladder**:

| class | ⟨x,y⟩ | valency | meaning |
|---|---|---|---|
| 0 | +1 | 1 | identity |
| 1 | +φ/2 (+0.809) | 12 | nearest shell (icosahedron of centres) |
| 2 | +1/2 | 20 | |
| 3 | +ψ/2 (+0.309) | 12 | |
| 4 | 0 | 30 | **the equator / 30-belt** |
| 5 | −ψ/2 | 12 | |
| 6 | −1/2 | 20 | |
| 7 | −φ/2 | 12 | |
| 8 | −1 | 1 | **antipode (the fold)** |

`1-12-20-12-30-12-20-12-1`. The scheme's relation classes *are* the latitude shells: class 0 is the
identity, class 8 is the antipode (C¹⁵ = −I lives here), class 4 is the 30-belt equator. Sample
intersection numbers: p¹₁₁ = 5, p²₁₁ = 3, p³₁₁ = 1.

**What this settles:** the equitable partition of the previous section is not a lucky coarse pattern —
it is a **sub-structure inside a bona fide 9-class association scheme** whose classes are the latitudes,
whose fold and equator are named relations. The compute architecture (fibers, loops, seams) lives
inside that scheme.

Honest calibration: the closure and the 9 classes are **measured, zero-violation**. That 2I (a group)
carries an association scheme is close kin to its conjugacy-class scheme, so it is not a surprise to a
group theorist — but the concrete angular realization, with the latitude ladder as valencies and the
fold/equator as relations, is a clean instantiation, and the genuinely new content is that the
fiber-loop compute grammar sits as a sub-structure within it.

# What this means for scale-up — the fiber driver

Earlier we classified the 20 fibers against the two candidate plates A={0,3}, B={1,2}: **18 fibers
bridge A↔B (inter-seam channels), 2 stay intra-plate (the service loops).** Combined with the grammar
above, the channels are not arbitrary — a fiber's role is fixed by which seam it carries:

- **service loop (Q8, 1-loop):** self-contained anchor — the seam's own local bus.
- **short bridge (Q8↔φ, 2-loop):** couples the integer seam into the φ fabric.
- **even bridge (half↔φ, 3-loop):** couples the golden-field seam into the φ fabric.

A **fiber driver** for inter-seam transport therefore has a fixed, small routing vocabulary: two
service loops and eighteen bridges, in three known shapes. When plating scales, the wiring does not
have to be rediscovered — the incidence grammar names every channel and what it connects. The
untouched-8 are not spare; they are the router.

# Honest line — measured vs. design

- **Measured, exact, reproducible** (`fiber_incidence.py`, `grammar_invariance.py`): the two loop
  systems (4×30, 20×6), the transversality counts, the 20×4 incidence matrix, the three-pattern
  grammar, the type-disjointness, the 6-6-6-6 Hurwitz split, the two service-loop identities, the
  **tick-invariance of the 2/6/12 partition across all 480 valid ticks**, and the **9-class
  association scheme** (Bose-Mesner closes, 0 violations, valencies = latitude ladder).
- **Design layer** (well-supported, not a second measurement): calling the k-pairs {0,3}/{1,2}
  "plates," the 18 bridges "fiber-driver channels," and the whole thing a "wiring grammar for
  scale-up." The geometry supplies the structure; the architecture reads it. With only three patterns
  and clean disjointness, the reading is strongly supported — but it is a reading.

# Reproduce

```
python3 fiber_incidence.py      # prints the 20x4 matrix, the grammar, the service loops
python3 grammar_invariance.py   # tests the grammar across all 480 valid ticks (invariance)
python3 assoc_scheme_test.py    # proves the 9-class association scheme (Bose-Mesner closure)
```
Needs only `machine_init.hex` (the 120 vertices) in the same folder. The tick (`C = g5·q·g6`), g5, g6,
and the golden-field arithmetic are defined at the top of the script, matching the RTL verbatim.

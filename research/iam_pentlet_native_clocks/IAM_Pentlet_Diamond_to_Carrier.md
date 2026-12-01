# IAM Pentlet from Reachability Diamonds to Native Reversible Carriers
Technical research explainer and verification record | 1 December 2026
Prepared for Aaron Stewart | IAM computational research

## Executive overview
The reachability diamond began as a way of asking which events can connect two vertices of the 600-cell over a finite number of ticks. The investigation has since produced a candidate native computational architecture: an exact 25-dimensional information sector, a geometric family of 30 phase operations, two reversible clock families, and an H5 carrier that completes each phase into an integer-reversible transformation. The latest work establishes when the phase history can be recovered from the data it transforms.

The central result is that routing and arithmetic need not be specified by unrelated address tags. The geometry gives us a local relation between successive sewn edges; the H5 ring associated with a reflection-fixed orientation supplies the scalar that completes the phase operation. The completed maps preserve the original signed-root routes while eliminating their dyadic lattice index. The resulting circuits generate quadratic and quartic finite-difference String recurrences.

The scope is mathematical and computational. We call this structure the **pentlet** in the IAM; **temporal quintet** remains the terminology of the Prime Framework physics corpus. A graph diamond is not a physical light cone, and the proposed computational phase selection and H5 sewing are not derived physical laws. The work establishes algebraic feasibility and finite enumeration certificates, not an autonomous hardware implementation.

| Stage | Principal result |
|---|---|
| Endpoint diamonds | Nine shortest-path classes across 14,400 ordered pairs |
| Pentlet and lag | 25-dimensional projector; delay cohorts retain direction information |
| Phase construction | 30 native sewn edges; H6 cycles and C4 reflections |
| Reversible control | 12 five-step and 12 ten-step clocks per optimal rule |
| Native carrier | 30 determinant-one completed phase maps, 180 root routes unchanged |
| String arithmetic | Quadratic one-factor and quartic bilateral evolution |
| Observability | Two geometric phases identify a context; four bilateral transitions distinguish full-rank rational histories |

This report follows the derivation rather than presenting these as isolated results. Each stage includes the evidence, the reason it mattered, and the limitations that motivated the next experiment.



## 1 Reachability diamonds and endpoint classes
The carrier is the 120 vertices of the regular 600-cell, represented by unit icosians in exact golden arithmetic. Each vertex is encoded by four coordinate pairs (a,b), with components (a+bφ)/2 and φ²=φ+1. The 12 nearest neighbors of a vertex form an icosahedral vertex figure. Graph paths use those directions; graph distance is not a physical distance or duration.

Let p be an ancestor, q a descendant, and N the number of discrete steps. For a chosen transition graph G, define Fₖ as the vertices reachable from p in exactly k steps, and Bₖ as those from which q is reachable in exactly N−k steps.
> Dₖ(p,q;N) = Fₖ ∩ Bₖ,     k = 0,…,N.
The time-unrolled diamond consists of events (v,k) with v in Dₖ and edges between successive slices according to G. The same vertex at two ticks is two distinct events. For a symmetric adjacency matrix A, the exact number of N-step walks from p to q is (Aᴺ)ₚq. The shortest duration h is the least N with a nonzero count; ν is the walk count at h.

*Figure note: actual native shortest diamond for displayed vertices 1 and 46: three hops, eight paths, 1–4–4–1 events.*

The v10 Workbench allows arbitrary endpoints, native or shadow edges, H30/H6/H5 forward or mixed transitions, inverse H30 and orthogonal partners, with an optional wait. The choice of transitions matters; a reachable interval under one rule need not be reachable under another. The slice slider, path-count display, time-unrolled lattice and CSV export make the model inspectable. [S1]



## 2 The complete shortest diamond census
Recomputing all 14,400 ordered endpoint combinations with the canonical native and golden-conjugate adjacencies gives the following nine classes in each graph. The shortest diamond slice profile records the number of distinct events in each successive slice, rather than the number of paths through it.

| h | ν | Endpoints per source | Ordered pairs | Slice profile |
|---|---|---|---|---|
| 0 | 1 | 1 | 120 | 1 |
| 1 | 1 | 12 | 1,440 | 1–1 |
| 2 | 1 | 12 | 1,440 | 1–1–1 |
| 2 | 3 | 20 | 2,400 | 1–3–1 |
| 3 | 1 | 12 | 1,440 | 1–1–1–1 |
| 3 | 8 | 30 | 3,600 | 1–4–4–1 |
| 4 | 1 | 12 | 1,440 | 1–1–1–1–1 |
| 4 | 27 | 20 | 2,400 | 1–6–7–6–1 |
| 5 | 12 | 1 | 120 | 1–12–12–12–12–1 |

The diameter is five. The antipodal endpoint is unique for each source and has twelve shortest routes. Each is a five-step continuation along one of the twelve native directions. There are 50 time-unrolled events in that shortest antipodal interval; its twelve branches must not be confused with all unrestricted walks of length five.

The golden shadow has the same census but different assignments to endpoints. Golden conjugation σ(φ)=1−φ exchanges the native class (h,ν)=(1,1) with (3,1). The 12 shadow directions can be represented as the third powers of the corresponding native directions; a native nearest-neighbor hop and a shadow hop are different operations.

**Why it matters.** For an endpoint pair, shortest-route multiplicity and slice structure reveal channels that are obscured by a single distance number. The distinction between restricted shortest paths and unrestricted adjacency powers leads directly to the pentlet cancellation experiment.

The census above was rechecked for this report using exact integer matrix powers of both 120×120 adjacency matrices. [S1, S2]



## 3 The pentlet projector and directional lag
Define A as native adjacency, S as golden-shadow adjacency and O as orthogonality adjacency on the signed 120-vertex carrier. With I the identity, the exact projector numerator is
> Q = O(O+10I)(30I−O),     Π = Q/2304.
The certificate checks Q²=2304Q, tr Q=25·2304, AQ=SQ=0 and JQ=Q, where J is the antipodal permutation. Thus Π is a rank-25 projector on an even information sector. The twelve native and twelve shadow directional shifts individually preserve that sector, even though their total adjacency sums annihilate it.

The six decagonal orientations arise from six order-ten cyclic subgroups. Their six-coordinate permutation representation has the zero-sum contrast factor V={x: Σxᵢ=0}, of dimension five. Left and right factors give V⊗V, represented by a 5×5 payload X. The original 120-coordinate field is the redundant carrier representation of the 25 independent coefficients.

Take one distinguished native direction T as early and A−T as late. The one-hop delayed operator is H(z)=T+z(A−T), where z records the late cohort. On Π, A−T acts as −T. Therefore
> H(z)ⁿΠ = (1−z)ⁿTⁿΠ.
Each cohort d carries (−1)ᵈ binomial(n,d) TⁿΠ. This identity creates the String-like alternating binomial coefficients 1,−1; 1,−2,1; and so on, while the sum over all cohorts vanishes at z=1.

The exact audit verified all 32 length-five native/shadow schedules using matched T and T³, and all six lag cohorts in each. For five native hops, T⁵=J; the sum of the twelve pure directional geodesics is 12J, hence 12Π on the pentlet. In contrast, unrestricted A⁵Π=0. The endpoints agree while the contribution ledger differs.

Among 132 ordered distinct native direction pairs, 120 do not commute and 12 commute, both on the full carrier and on Π. Consequently, the ordering of direction operations is generally meaningful even when their aggregate sums annihilate the field. [S2]



## 4 From lag cohorts to three phase schedules
The early/late experiment exhaustively split the twelve directions into 4,096 subsets. The rank census on the five-dimensional factor was as follows.

| Factor rank | Binary early late subsets |
|---|---|
| 5 | 2,580 |
| 4 | 1,234 |
| 3 | 220 |
| 2 | 60 |
| 0 | 2 |

Moving from two to three lag bins gives 3¹²=531,441 ordered assignments. Individual bins need not be invertible; their stacked observations can still reconstruct the whole input. In 10,620 all-singular assignments the stacked read nevertheless had rank five. Full 25-dimensional examples with individual ranks such as 10,15,15 and 20,20,20 retained stacked rank 25. Of those rank-five all-singular assignments, 7,380 had a regular matrix pencil (nonzero determinant polynomial), while 3,240 did not.

The important control is that recovery is not equivalent to numerical conditioning or to each map being invertible. The audit found no exact tight all-singular ternary frames. There was an exact integer/rational reconstruction from a suitable regular all-singular pencil; this was a candidate readout, not yet the native schedule. [S3]

The atlas clock C(q)=g₅ q g₆ fixes a natural two-sided H30 motion. Conjugation by the native H6 arm divides the twelve directions into four cycles of three; the H5 arm gives two poles and two cycles of five. Selecting one direction from each H6 orbit produces a four-direction phase.

There are 81 choices per H6 axis (three choices in each of four orbits). In the actual H6 orbit family, 48 assignments have three rank-five phases, 18 have rank-four phases with a regular pencil, nine have rank-four phases with a singular pencil, and six fail stacked rank five. A simple nearest-dot H5 anchor is tied in all 240 ordered anchor cases. An oriented lexicographic reference rule resolves those ties and produces 240 schedules, all rank-five in each phase. Across their three phases, 720 occurrences collapse to 30 distinct masks.

The oriented reference rule was a proposed selector, not a uniquely forced arrival-time law. The later edge construction replaces its opaque enumeration with geometric incidence. [S4]



## 5 Phase algebra and native inverse routes
Let P be one of the thirty original four-direction phase sums, restricted to V. All have determinant 4 and the same characteristic polynomial:
> χₚ(λ) = (λ²−λ+1)(λ³+λ²+5λ−4).
They are invertible over the rationals. Cayley–Hamilton gives
> 4P⁻¹ = P⁴ + 5P² − 8P + 9I.
The division by four is a lattice obstruction, not an indication of lost rational information.

The three-phase schedule preserves order dependence: phase commutators have rank four, as does the difference between the forward and reversed three-phase words. Two phase generators span a 25-dimensional endomorphism algebra by word depth five, with successive ranks 1,3,7,15,24,25. Independent left and right actions commute across the factors; the combined 625-dimensional word basis has full rank modulo 1,000,003, proving full rational rank. This establishes linear-span capability, not an unrestricted native instruction set. [S5]

The inverse was then expressed using nonnegative route multiplicities rather than a generic polynomial evaluator. On the projective 60-element carrier, the reference phase U and route combination K satisfy
> UK = KU = 4I + (2I+R₂+R₃)A.
Here R₂ and R₃ are the two reference projective shifts indexed 2 and 3, and A is the full native direction sum in the group ring. Because AΠ=0, the extra terms are null on the pentlet and the product acts as 4Π. Conjugation carries the same certificate to all 30 masks.

The reference K uses multiplicities 2,3,3,1,1,1,1,1 on projective labels 1,2,3,14,15,34,35,46. Their sum is thirteen and their shortest native carrier-hop cost is seventeen. Exact dual inequalities certify a lower bound of thirteen for the nonnegative route count and seventeen for the hop cost conditional on attaining thirteen. These are costs in that specified projective route model, not measured FPGA latency. [S6]

The temporal observation matters: recovering a projected field by cancellation is not the same as returning a clock address to its origin. The original 3-tick monodromy has determinant 64, is not scalar, and has characteristic polynomial λ⁵−24λ⁴+182λ³−488λ²+213λ−64.



## 6 Rectangle tokens and orientation relationships
The five-dimensional contrast basis is bᵢ=eᵢ−e₅ for i=0,…,4, where the six eᵢ are orientation coordinates. A bilateral basis is the 25 products bᵢ⊗bⱼ. In the six-by-six representation each rectangle has four signed corners (+,−,−,+), and all row and column sums vanish.

The exact rectangle audit established rank 25 for the token basis and an integer encoder/decoder for the full field. The redundant carrier field coefficients lie between −2 and +2 for the basis. All 600 direction/basis tests (12 directions × 25 tokens × two sides) passed. Native and shadow null blocks balance on all 25 basis tokens, and the 52-route round-trip ledger cancels back to four original rectangle tokens. On the arbitrary even 60-dimensional field, the residual has rank 35 and kernel dimension 25, identifying the pentlet as the exact cancellation sector. [S7]

A signed one-factor root is rᵢⱼ=eᵢ−eⱼ for i≠j. There are 30. Restricting to phase moves that carry one root to one root yields 180 directed transitions, each with six outgoing choices. For any starting root:

| Shortest number of root moves | Destinations first reached |
|---|---|
| 0 | 1 |
| 1 | 6 |
| 2 | 22 |
| 3 | 1 |

The final destination is precisely its sign reversal, with eight shortest three-move paths. Left and right sides have the same edge incidence in this root graph, although their operators need not be identical. A fixed three-phase schedule permits at most two consecutive root moves; a geometric selector is required for longer autonomous routes.

The signed rectangular quotient has 450 states because reversing both one-factor roots produces the same tensor. Serial one-factor moves give outdegree 12 and maximal distance four. Allowing simultaneous two-factor moves gives outdegree 46 and maximal distance three. These counts measure a finite relationship space; they do not imply a 9-bit linear address register or sequential instruction bus.

The next question was how to replace labels for those relationships by the native geometry that actually connects them.



## 7 The native edge and reflection dispatcher
The 30 distinct four-direction masks turn out to be exactly the 30 edges of the icosahedral vertex figure. The phase consists of the two triangular faces incident to an edge, including the central edge's two endpoints and their two common neighbors. All thirty anchored masks match this construction, with no missing or extra masks. [S8]

*Figure note: the native phase is the union of two icosahedral triangular faces sewn along their common edge.*

Under H6 conjugation, the six decagonal orientations split into two complementary three-cycles. The phase acts as a bijection F from one triple to the other: its three source-root pairs are the edges of the source triple. There are ten source triples (three masks per triple); each signed pair belongs to two source triples and each triple offers three reflection choices. That explains six outgoing routes geometrically.

For unoriented imaginary axes u,v,w, the sign of (u·v)(v·w)(w·u) is invariant under choosing the signs of the individual axes. Every source triple has negative sign; every complement has positive sign. A separate oriented determinant test selects the correct sewn edge from the two opposite possibilities for a given C4 reflection. The convention-dependent determinant sign was verified for all thirty selected and thirty rejected cases.

A unique C4 reflection exchanges the two central edge ends and fixes one orientation in each triple. Its fixed pair anchors the bridge. If g denotes the H6-induced three-cycle action, the remaining correspondence satisfies
> F(gx) = g⁻¹ F(x).
This identity was verified for all 30 bridges. The opposite rotational sense of the two cycles is why a single fixed pair determines the other matched orientations. We can specify a channel by its native triple, reflection and sewn edge rather than a numbered record.

There are ten matching types with three masks per type; none coincide with the five Q8-derived orientation matchings. The H6/C4 bridge structure therefore should not be conflated with the separate Q8 geometry.



## 8 Lag symmetry and reversible clock families
An instantaneous signed root has a twofold residual projective stabilizer. It exchanges its six permitted outgoing masks in pairs, fixing none. Consequently a deterministic equivariant selector cannot choose one of those six channels from the isolated root alone. A valid incoming arc, however, has trivial stabilizer in all 180 cases. The lag supplies the relational asymmetry.

The first rule maximized overlap of successive four-direction supports and broke the remaining 60 ties by signed endpoint preference. It generated 24 cycles of length five but absorbed 60 transient states. This rule was rejected for a lossless architecture.

The arc geometry has three free projective orbits of 60, distinguished by whether the central sewn edge contains the positive, the negative, or both source-root orientations. For each representative there are six continuations, so there are 6³=216 equivariant selectors. Each target orbit is available twice per source orbit; requiring a permutation of the three orbits gives 3!·2³=48 lossless selectors. Exhaustive checking confirms these counts.

Of those, two maximize total overlap under the reversibility constraint (eight shared directions summed over the three representatives). They are exchanged by signed-root reversal. Both give the same inventory:
> 12 × 5 + 12 × 10 = 180.
The within-family projective rotation has scalar φ/2 in the positive quaternion lift, corresponding to a 72° spatial rotation; h⁵=−1 and h¹⁰=1. The single-family clock closes projectively after five transitions and the alternating-family clock after ten. With the positive lift, their signed returns are ten and twenty transitions respectively. The projective algebra itself does not force the sign of the lift. [S9, S10]

Original phase accumulation on a period n has Smith normal form diag(1,1,1,1,4ⁿ). Therefore one arithmetic direction contains the whole lattice index, even though the route itself is reversible. Clock closure, data closure and spinor closure are distinct.

The overlap objective is a research choice. The finite-algebra result proves what that choice does; it does not claim that maximum overlap is the only admissible IAM law.



## 9 The native H5 residue carrier
The lattice obstruction is common to all original phase sums. Every P has Smith factors (1,1,1,1,4). Combining two phases from any complete disjoint four-four-four partition reduces the final factor to 2; it cannot remove the last parity direction. Modulo two, the kernel is the six-coordinate all-one vector, which belongs to the zero-sum module in characteristic two.

The order-four kernel has generator kⱼ≡1+2eⱼ (mod 4). Its exceptional axis j is, in every phase, the **destination-fixed orientation of the C4 reflection**. This is a geometric selector for the missing relationship. Each of the six decagonal axes has two native five-direction H5 rings. All twelve ring operators are integer-unimodular, and either ring about axis j returns the scalar
> r = (Rx)ⱼ = −xⱼ.
No additional factor or arbitrary carry location is needed.

For the local frame (a,b,c,d,e,f), a is source-fixed, d is destination-fixed, b and c are the two other source orientations, e and f their matched destinations. Write y=Px. Keep y_b,y_c,y_e,y_f and r=−x_d. The exact inverse is
> x_a=−y_e−y_f−3r,      x_b=y_e+r+y_b
> x_c=y_f+r+y_c,      x_d=−r
> x_e=r−y_b,      x_f=r−y_c.
The five retained coordinates have a unimodular coefficient matrix in the contrast lattice. To complete the phase on the original six-coordinate lattice, replace the source-fixed output y_a by r and restore the destination-fixed output by enforcing the zero-sum constraint. Call this completed operator T_m.

| Verified completion property | Result |
|---|---|
| Completed maps | All 30 have determinant +1 |
| Original root moves | All 180 unchanged |
| Local inverse | Addition, subtraction, small integer scaling |
| Independent dimensions | Five per factor; 25 bilateral |
| Covariance | All 1,800 phase/frame tests pass |

The construction is integer-reversible, and consequently reversible modulo every integer modulus; fixed-width modular wrap is not exact unbounded arithmetic. The phase completion reallocates the five output degrees of freedom, rather than preserving all original raw phase outputs unchanged. All original routed roots are preserved because the residue vanishes on their source triple. [S11]



## 10 Completed clocks and String propagation
For one of the completed reversible clock paths, let W₅ or W₁₀ be the ordered product of the actual phase transfers over a projective period. With G the within-family rotation, the co-moving products satisfy W₅=(G⁻¹T₀)⁵ and W₁₀=(G⁻¹T₁T₀)⁵. Both have determinant one. Across all 180 transition states under both polarity rules their characteristic polynomials are:
> χ₅(λ) = (λ−1)³(λ²+1)
> χ₁₀(λ) = (λ−1)(λ⁴−67λ³−759λ²−2740λ+1).
Each has a one-dimensional fixed eigenspace. The five-step clock is not a periodic data identity: the unity component has nontrivial Jordan structure. Define N=W₅⁴−I (a twenty-transition return). Exact certificates show rank N=2, rank N²=1 and N³=0. Therefore
> W₅⁴ⁿ = I+nN+binomial(n,2)N².
If xₙ is sampled at twenty-transition returns, its second finite difference is constant, N²x₀, and its third difference is zero. This is a degree-at-most-two Base String; the degree is exactly two when N²x₀≠0. The second difference lies in the routed root direction. With r the signed root, j the destination-fixed orientation, and t the third source orientation absent from r, the certificate gives N²x=±200r(xⱼ+xₜ); sign depends on the selected polarity convention.

For simultaneous twenty-transition returns on both factors, define J=(I+N)⊗(I+N)−I. Its successive ranks are 14,8,2,1,0. The fourth difference is constant, J⁴X₀, and fifth difference zero; J⁴=6N²⊗N². This produces a degree-at-most-four String on the full 25-dimensional pentlet, with exact degree four for nonzero fourth difference.

| Period operator | Exact order modulo 2ᵇ (b≥1) |
|---|---|
| Five-step W₅ | 2^(b+2) |
| Ten-step W₁₀ | 7·2^(b−1) |

These are counts of complete projective periods, not ticks. The modulo-two orders are 8 and 7; the first two 2-adic valuations of the corresponding identity differences are 1 and 2, yielding the subsequent doubling by the usual squaring argument. [S12]



## 11 Two phase history and one sided observability
Each of the two optimal rules generates the same phase-only progression. A single phase has six possible incoming root states; two consecutive phases distinguish all 180 incoming states under a fixed polarity. The phase continuation itself is polarity-independent.

The two-phase adjacency is symmetric and has three relation families, each containing 60 ordered pairs. These are defined by the shared phase support and the source- or destination-fixed orientation of their C4 reflections. The successor is selected by family and by the lagged overlap with the phase preceding the current one.

| Incoming family | Shared directions | Shared fixed orientation | Next family | Overlap with earlier phase |
|---|---|---|---|---|
| A | 3 | Destination to source | A | 2 |
| B | 3 | Source to destination | C | 2 |
| C | 2 | Source to source | B | 3 |

The rule selects a unique next edge in all 180 cases. A forms twelve five-step loops around the twelve native icosahedral directions. The C relation by itself forms six pentagons, one for each source-fixed decagonal orientation. B and C alternate to generate the twelve ten-step loops.

For a known one-sided action Y=TₘX, the lagged payload may identify the operation without a separate label. Two alternatives collide when (Tₘ−Tₙ)X=0. Across all 435 unordered phase comparisons, 240 differences have rank five and 195 have rank four over the rationals. Therefore any matrix payload of rank at least two determines a unique prior phase. All 180 signed-root transitions also individually identify their mask; exceptional generic rank-one inputs exist on 165 rational lines, with at most two colliding masks for a nonzero such input.

Modulo two the difference ranks are 5 (120), 4 (210), 3 (90), and 2 (15). A matrix with rank at least four modulo two identifies the phase uniquely modulo any 2ᵇ by reduction. Thus three successive observable payload states can recover two consecutive one-sided phases in these conditions and drive the geometric rule, once initialized on an admissible history. This is an identifiability statement, not a demonstration of a local readout circuit. [S13]



## 12 Bilateral observability and the remaining problem
When both phase operations are unknown, observation has the form Y=TₐXT_bᵀ. Two distinct alternatives collide precisely if
> (T_c⁻¹Tₐ)X = X(T_b⁻¹T_d)ᵀ.
This is an intertwiner between relative maps. Even invertible X can satisfy that relationship. There are 30²=900 bilateral operators; 404,550 unordered distinct pairs have the following exact ambiguity dimensions.

| Nullity of bilateral difference | Unordered comparisons |
|---|---|
| 0 | 288,000 |
| 1 | 70,200 |
| 2 | 3,600 |
| 3 | 3,600 |
| 5 | 38,700 |
| 9 | 450 |

The finite enumeration reduces the 900 one-sided ordered relative comparisons to 16 independent conjugacy orbits (14 of size 60 and two of size 30). For longer histories each side has 180 possible initial phase pairs; ordered comparisons between histories reduce to 540 free projective orbits. For an invertible rational X, similarity of corresponding prefix relative maps is necessary. The test filters by characteristic polynomials and traces of prefix products, then solves the exact joint intertwiner equations.

| Consecutive native transitions | Full rank rational identification |
|---|---|
| 1 | Counterexample exists |
| 2 | Counterexamples exist |
| 3 | Counterexamples exist |
| 4 | All different histories distinguished |

After two transitions, 46 surviving representative pairs have invertible witnesses; after three, two survive. By four, all 537 distinct representative pairs remaining after the necessary invariant checks have zero joint kernel. The certificate also verifies a scaled integer witness that collides through three observations and separates on the fourth.

This four-transition result needs an invertible rational payload and the specific admissible native continuation rule. It does not establish unique identification for singular states, simultaneous modular observations, or arbitrary phase sequences. The next test is whether independent shadow or orthogonal carrier observations resolve remaining intertwiners concurrently, avoiding an extended temporal observation interval. [S14]



## 13 Current architecture and research plan
The diamond-to-carrier work establishes a mathematical chain. Reachability identifies channels and counts routes; directional lag separates contributions that cancel in an aggregate; the projector identifies the 25-dimensional information sector; H6/C4 incidence identifies geometric operations; H5 supplies the residue that makes the proposed phase completion unimodular; successive geometric relations determine a reversible clock; and the resulting transfers generate finite-difference Strings.

| Architectural layer | Native relationship | Current status |
|---|---|---|
| Carrier | 120 unit icosians; native and shadow shifts | Exact geometry |
| Information | Even projected sector V⊗V | Rank 25 certified |
| Routing | Sewn edges, H6 triples, C4 fixed pair | Exact finite incidence |
| Arithmetic | H5 residue completion Tₘ | Proposed rule, verified unimodularity |
| Control | Two-phase A/B/C relation | Proposed rule, reversible certification |
| Computation | Co-moving period operators and Strings | Exact recurrences |
| Readout | Lagged one-sided or bilateral observation | Conditional identifiability |

The principal architectural idea is the concurrent movement of relationships through coupled holonomies. A phase is a geometric event; data is a contrast field. Coordinates and matrix products in the certificates are verification representations, not a prescription to implement indexed memory, instruction fetch, or conventional ALUs.

What has not yet been built is the hardware mechanism for local, asynchronous or clocked selection from the observed information. The 25-dimensional closure does not prove that history is automatically retained in a single snapshot. The underlying phase transfer can be integer-reversible while a controller that guesses a wrong phase loses the intended computation.

The next work should check shadow and orthogonal observation independently of the phase register, characterize singular and modular bilateral observability, and determine how the carrier preserves lag through local coupling. Only then should we derive RTL, estimate resource and timing costs, and compare against the existing IAM fabric.

The compute pentlet remains distinct from the physical temporal quintet. No fifth-force value or physical spacetime law follows from the determinant, period, or finite-difference certificates reported here.



## 14 Verification sources and reproduction
The entries below identify the underlying certificates and outputs. The seven most recent experimental pairs are committed under the private IAM research branch; the earlier diamond, lag, and inverse results remain separately preserved. The reconstructed completed-clock certificate was rerun successfully; it is equivalent in tested conclusions, not claimed to be byte-identical to its earlier transient draft.

- S1: v10 Causal Diamond Workbench — [Viewer](https://chatgpt.com/library?file_id=libfile_fcd653273ce48191aec55f43cfd534fc&account_id=personal)
- S2: Pentlet lag diamond — [Code](https://chatgpt.com/library?file_id=libfile_787e99b4a77881918cf8f30307385369&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_f6ec0d19e2788191988bf423fd99f4b1&account_id=personal)
- S3: Ternary lag recovery — [Code](https://chatgpt.com/library?file_id=libfile_0aa0b2558bf88191b4167402b2cf0e10&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_3f4f805b5cec8191abc7c4694e5f6da4&account_id=personal)
- S4: Holonomy anchored lag schedule — [Code](https://chatgpt.com/library?file_id=libfile_b1b24f51db488191b5e89945f7d1fbe9&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_5ffcf5004b008191998e437e018821e5&account_id=personal)
- S5: Two sided phase operator algebra — [Code](https://chatgpt.com/library?file_id=libfile_ecc2ee0fd7f08191988f9a6e235f12e9&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_059388f7bfe48191978dbe4b8f1320ce&account_id=personal)
- S6: Native route inverse — [Code](https://chatgpt.com/library?file_id=libfile_de77c2679de081918aae89585840d60e&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_f892f8bc83a48191bc37186db1359f38&account_id=personal)
- S7: Rectangle token cancellation — [Code](https://chatgpt.com/library?file_id=libfile_381fb633ffa0819183d806e963ed84c3&account_id=personal) | [Results](https://chatgpt.com/library?file_id=libfile_01d3c66666b881918b200681e2f4&account_id=personal)
- S8: Relational edge dispatch — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_relational_edge_dispatch_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_relational_edge_dispatch_results.txt)
- S9: Lag reversible clock — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_lag_reversible_clock_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_lag_reversible_clock_results.txt)
- S10: Spinor monodromy — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_spinor_monodromy_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_spinor_monodromy_results.txt)
- S11: Native H5 carrier — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_native_H5_carrier_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_native_H5_carrier_results.txt)
- S12: Completed clock String — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_completed_clock_string_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_completed_clock_string_results.txt)
- S13: Phase history — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_phase_history_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_phase_history_results.txt)
- S14: Bilateral observability — [Code](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_bilateral_observability_verify.py) | [Results](https://github.com/KromeMint/icosian-lattice-computer/blob/research/iam-pentlet-native-clocks/research/iam_pentlet_native_clocks/IAM_pentlet_bilateral_observability_results.txt)

Repository branch: research/iam-pentlet-native-clocks, directory research/iam_pentlet_native_clocks. The recorded head for the bilateral work is 388458cfca35be5a3a33f21a1533219ae03cdcae. Scripts embed canonical golden limbs and require Python 3, NumPy and SymPy. Run each verifier independently; for example, python IAM_pentlet_bilateral_observability_verify.py. See the branch README for setup and scope. Captured results are alongside the scripts.

The proof strategy combines direct integer identities, finite exhaustive enumeration, exact ranks and Smith forms, and symmetry orbit reductions. Rational rank conclusions are distinguished from modular rank results, and conditional observability is distinguished from universal reversibility. No measured silicon performance is claimed.


# M24: the native two-body potential is the RESOLVENT -- nine literals, from F3/R7

> ⛔ **THIS FILE WAS WRITTEN AT `080907Z`, AFTER THE FACT.** The milestone existed only as a
> commit message (`57665c8`) until now — a gap against the standing discipline that every
> milestone is a `.md` on disk, not just a commit body. The filename carries `approx` because
> the work predates this write-up by minutes and I will not invent a precise stamp for it.
> See [`DTG-CORRECTIONS.md`](../DTG-CORRECTIONS.md).

Commit: `57665c8`

```
CO 080930Z: "you are also going to need to look at the field equations to do better
and more native approach to two body physics sir." Read
C-PrimeFramework_FieldEquationsV_3 (the CurrentNewTheoryV_9 copy, per the dating
rule -- later supersedes the Corpus-To-Be-Consolidated one).

⛔⛔⛔ TWO OF MY OWN RESULTS FROM TONIGHT ARE HIS THEOREMS, AND I REPORTED THEM AS
CARRIER PROPERTIES I HAD FOUND. Table 1.2, graded THEOREM:
    diameter | graph diameter | 5 | CAUSAL DEPTH OF THE TEMPORAL FIELD | THEOREM
    classes  | conjugacy classes | 9 | sector map (R28) | THEOREM
and table 1.1, graded THEOREM:
    phi/2 | 0.809017 | adjacency overlap <v,w>; TICK CONTRACTION RATE
    gap   | 1 - phi/2 = 1/(2phi^2) | TEMPORAL-FIELD RELAXATION GAP
I measured diameter 5 and nine shells independently and called them findings about
the carrier. They are named, graded rows in his field equations. The measurement
stands; the novelty claim does not.

⛔⛔ AND IT FOUND A REAL DESIGN ERROR IN WHAT I BUILT AN HOUR AGO. F3 verbatim:
  "|lambda_2| = phi/2 sets the rate (R6). THE PROPAGATIVE TICK TRANSFERS ONE HOP PER
   TICK (A2b) with causal depth = diameter 5 (R7); the cross-scale order-30 beat
   re-injects the deficit... the coupling constant G_nat inherits the gap 1/(2phi^2)."
F3 names TWO mechanisms. The propagative tick is the ONE-HOP ADJACENCY TRANSFER; the
order-30 beat is C. MY causal_pair OFFSETS C BY THE DEPTH -- and I measured myself
that C is NOT an adjacency step (0 of 120 land on a neighbour). The depth is his
theorem and it is right; THE OPERATOR I OFFSET IS THE WRONG ONE. Logged, not patched
over: causal_pair as shipped is a valid read-only comparison arm, but it is not F3's
propagative tick and must not be described as one.

HIS TABLE REPRODUCED ON HIS OWN CARRIER (normalized 12-regular adjacency):
   +1.000000000000000 mult  1   1
   +0.809016994374948 mult  4   phi/2   <- lambda_2, matches F3/R6 to 3.3e-16
   +0.539344662916633 mult  9
   +0.250000000000001 mult 16   1/4
   +0.000000000000001 mult 25   0
   -0.166666666666666 mult 36   -1/6
   -0.206011329583298 mult  9
   -0.250000000000000 mult 16   -1/4
   -0.309016994374947 mult  4   -(phi-1)/2
 multiplicities [1,4,9,16,25,36,9,16,4] = SQUARES of [1,2,3,4,5,6,3,4,2], sum 120
 gap == 1 - phi/2 == 1/(2phi^2) EXACTLY;  causal depth == diameter == 5

THE NATIVE TWO-BODY POTENTIAL IS THE RESOLVENT (I-P)^+ ON THE MEAN-ZERO SUBSPACE,
AND IT IS A CLASS FUNCTION WITH EXACTLY NINE VALUES -- constant on each separation
shell to 1.3e-15, matching the "classes = 9" THEOREM row:
   cos(sep)     depth nodes      GREEN G(0,j)     my 1/|dr|^2
   +1.000           0     1       1.174920635            inf
   +phi/2           1    12       0.183253968       2.618034
   +1/2             2    20       0.040555556       1.000000
   +(phi-1)/2       2    12       0.005079365       0.723607
    0               3    30      -0.033333333       0.500000   <- exactly -1/30
   -(phi-1)/2       3    12      -0.058412698       0.381966
   -1/2             4    20      -0.070555556       0.333333
   -phi/2           4    12      -0.086587302       0.276393
   -1.000           5     1      -0.094920635       0.250000
⇒ NINE LITERALS, indexed by a shell that is already a free decode of the real limb
  pair. No division, no radial table, NO runtime select over a radius difference --
  strictly cheaper than the (2B+1)x8 select I was about to price in M23. And it
  CHANGES SIGN at the belt, which 1/|dr|^2 cannot do, so the two are different
  functions and the separation law I spent M23 making exact is not the interaction.

⛔ MY FOURTH PRECISION-THRESHOLD SELF-OWN OF THE WATCH: this script first reported
lambda_2 != phi/2 with a 3.75e-10 diff. I had ROUNDED the eigenvalue to 9 places and
then demanded 1e-12 agreement -- the apparatus guaranteed the failure. Now clustered
at full precision and compared unrounded: 3.3e-16. The four were the ladder identity,
the scan refit, the factorisation check, and this.

⛔ NOT CLAIMED: that this Green's function reproduces a MEASURED potential; that the
normalisation is right -- G_nat is a DEFINITION in his own table and kappa's gravity
reading is graded CONJECTURAL BY HIM, and I am not upgrading his grades; anything
about mass. Nothing here is synthesised, routed or on silicon.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>

```

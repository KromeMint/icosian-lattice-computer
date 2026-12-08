# Exact chart orbits and direction-first curve projection

2026-12-08. Continuation of EXACT_BOUNDED_PHASE_SUPPORT_2026-12-08.md. All arguments below are identities and integer inequalities; no factor-phase oracle is used. The direct engine targets the balanced positive factor rectangle, not unrestricted factorization.

## 1. The conserved coordinate

Let N=PQ, gcd(N,s)=1, a=P mod s, b=Q mod s, with residues in [0,s). The lift P=a+sX, Q=b+sY satisfies

    Y = alpha + beta X mod s
    alpha = ((N-ab)/s) a^(-1) mod s
    beta  = -b a^(-1) mod s.

The homogeneous lattice L(a,b) consists of v=(x,y) with bx+ay=0 mod s. It has determinant s, because (1,beta),(0,s) is a basis. For any nonzero x,y from this lattice define

    J = P y - Q x
    Z = P y + Q x.

Then Z=0 mod s, J is constant along the line of direction v, and

    Z^2 = J^2 + 4Nxy.
    J = a y - b x - s alpha x mod s^2.

The second congruence follows by substituting the lifted Y and using y-beta*x=0 mod s. Every genuine factor point therefore has a projected coordinate in exactly one progression modulo s^2 for each chosen v. The converse only needs the exact square condition:

    D=(J^2+4Nxy)/s^2 = z^2
    P=(J+s z)/(2y), Q=(s z-J)/(2x).

Test both signs of z, exact divisions, positivity/rectangle, and PQ=N. These checks are sufficient; no affine row origin, row basis, or integral row-j reconstruction is necessary. A candidate is allowed to recover a factor even if it belongs to a different original chart. The direct projection does not discard a chart if its suggested direction is zero or violates the word bound: it falls back to the prior complete chart engine.

For J=sh+r, N=s^2*nq+nr, 0<=r<s, 0<=nr<s^2:

    tail=2hrs+r^2+4nrxy
    D=h^2+4nqxy+tail/s^2
    D(J+s^2)-D(J)=2J+s^2.

The tail is divisible by s^2 in an admissible progression. This retains the prior quotient-first guard and exact periodic masks. Let S=P+Q, T=Q-P. Then

    2J=(y-x)S-(y+x)T, S^2=4N+T^2.

The previous integer supports and symmetric box bounds apply directly, without ever forming a row origin. At a negative coefficient, reverse the corresponding interval endpoint; the support enclosure is conservative. In the noncached chart-order version choose whichever valid basis vector gives the shorter bounded J interval. The fast variant only evaluates the support for the direction chosen by a conservative width proxy. Either choice is exact; it changes the number of hypotheses.

## 2. Square-unity orbits

For any z with z^2=1 mod s, z is a unit and z^(-1)=z. Multiply both residues by z:

    (a',b')=(za,zb) mod s,
    a'b'=N mod s,
    beta'=-b'/a' = beta mod s.

Thus the homogeneous lattice is unchanged, although alpha may differ. Swapping factor labels replaces beta by beta^(-1) and transposes the lattice. The unordered charts partition exactly into the orbits of square-unity multiplication and factor-label exchange. A representative is the smallest residue among all za and zb; the other coordinate is fixed by its product with N. Enumerate the unique unordered pairs in each orbit. Construct a basis once, reuse it unchanged or transposed, and compute only the translated J phase. A progression with the same direction, same phase modulo s^2, and same common geometric interval is identical and may be scanned once. No such deduplication removes a possible factor point.

The square-unity roots can be derived by prime-power sewing. For odd p, p^e divides (z-1)(z+1) and p cannot divide both factors, so z=+-1 mod p^e. For 2, the root is 1; for 4 the roots are +-1; for 2^e with e>=3 one of z-1,z+1 has 2-adic order 1, so the other is divisible by 2^(e-1). This yields exactly +-1 and 2^(e-1)+-1. Combine independent prime powers by the elementary CRT formula r_new=r+m*((u-r)*m^(-1) mod p^e). The composite Fibonacci scale F45=1134903170=2*5*17*61*109441 has sixteen roots. At F47=2971215073 (prime) there are two.

Caching under min(beta,beta^(-1)) preserves the ordinary chart traversal. If the inverse is chosen, exchange a,b and their inverses before computing alpha and J. A bounded cache can miss, collide, or become full: compute the frame locally in every such case. A frame contains the chosen direction and J bounds, which depend only on N,s,beta. It must not cache alpha or J phase across charts. This is an exact reduction in construction work, not a promise of reduced wall time.

## 3. Reverse the order: enumerate directions rather than charts

For an odd prime s>=32, use the positive norm

    M(x,y)=(x-y)^2+16(x+y)^2.

The transform (x,y)->(x-y,4(x+y)) has determinant 8. Thus the transformed homogeneous lattice has area 8s. Reduce any basis by swapping to make u shorter and subtracting the nearest integer multiple of u from v, until |u dot v|<=||u||^2/2 and ||u||<=||v||, with equal-length ties handled without cycling. Strict decreases of positive integer lengths terminate. Its area squared satisfies

    (8s)^2 = ||u||^2 ||v||^2-(u dot v)^2
            >= 3 ||u||^4/4.

Consequently a nonzero direction exists with M<=16s/sqrt(3)<9.24s. In fact u is shortest: for m*u+n*v, n=0 is immediate, |n|>=2 gives perpendicular norm squared >=3||u||^2, and |n|=1 nearest-integer projection is minimized by the reduced v. Unit chart residues imply that a zero component forces the other component to be a multiple of s, whose norm is at least 17s^2. Both components are therefore nonzero. The short vector is primitive as an integer vector: if d=gcd(x,y)>1 then d<s by the norm bound, invertible modulo the prime s, so dividing by d produces a shorter lattice vector. This argument does not automatically extend to composite s.

Reflection by simultaneous sign change and factor exchange allows a canonical direction y>=|x|>0 with x signed. For each chart either the original factor labels or their exchange have such a direction. Exact enumeration requires only

    (17x+15y)^2+64y^2 = 17 M(x,y)
    B=ceil(924s/100)
    1<=y<=floor sqrt(17B/64)
    (17x+15y)^2 <= 17B-64y^2.

Integer square roots give complete intervals of x; retain gcd(x,y)=1. Integer norm shells can be traversed by emitting the two differences of successive x intervals. An optional shortest-only screen for M>8s constructs an integer companion w with det(v,w)=s using Bezout, and shifts it by the integer multiple of v nearest in the weighted metric. If a strictly shorter independent vector exists it has determinant magnitude s (det>=2s would imply area>=16s, incompatible with M<=9.24s). All determinant-s companions differ by integer multiples of primitive v. Reject only when the nearest companion is strictly shorter. For M<=8s no independent vector can be strictly shorter by the area inequality. This screen is optional and was slower in one replay.

## 4. The two modular phases for each primitive direction

No chart residues are needed to find J phases. The conserved-coordinate equation requires

    J^2 = -4Nxy mod s^2.

The nonzero small components and gcd(N,s)=1 make the right-hand value a unit. For prime s choose any nonsquare g mod s. For each unit t in {-N} union the signed component range, choose e(t)=0 if t is square mod s, 1 otherwise; compute r0^2=t*g^(-e) mod s and lift once:

    r(t) = r0+s*k,
    k=((t*g^(-e)-r0^2)/s)*(2r0)^(-1) mod s.

Here t*g^(-e) is represented modulo s^2 before division. Direct expansion proves r(t)^2=t*g^(-e) mod s^2. A nonsquare target has no phase. If e(-N)+e(x)+e(y) is even, a square root is exactly

    j=2*r(-N)*r(x)*r(y)*g^((e(-N)+e(x)+e(y))/2) mod s^2.

The complete pair of roots is j and -j: for any other unit root R, s^2 divides (R-j)(R+j), while the two factors cannot both be divisible by the odd prime s. For each root, intersect its progression with the exact geometric bounds and test the same square masks and direct decode.

The phase also recovers the original residues when wanted: since ay=-bx mod s, J=2ay mod s, so a=J/(2y) and b=-ay/x mod s. Therefore the direction-first modular congruence has not introduced an unknown chart coordinate. The method uses an O(sqrt(s)) table of normalized roots, O(s) possible primitive directions, and all their bounded projected rows. It does not prove subexponential or polynomial factoring complexity; the traversal order changes which solution is found early.

## 5. Finite arithmetic and tests

C++ direct experiments retain N<2^125, 32<=s<=3e9, s<lo and qhi<s^2, with lo=ceil sqrt(N/2), qhi=floor(N/lo). The pure direction engine requires prime s. For a direction in the ellipse, M>=(|x|+|y|)^2, using either |x-y| or |x+y|, so |x|+|y|<=sqrt(B). For s>=37, B<=s^2/4; at the smallest admissible prime s=37 this is true (B=342, s^2/4=342.25). Hence the prior quotient-first bound applies throughout the admitted prime scales. All coefficients use signed/unsigned 128-bit arithmetic or explicitly bounded 64-bit products. Integer square root corrects an initial hardware estimate by exact multiplication. No imprecision enters acceptance.

Independent Python checks: 8,861 disjoint orbit classes, 24,284 unordered charts, 50,696 transported vectors, 15,380 prime-scale shortest-vector coverage checks, 8,635 normalized root-pair checks, and exact independent direct decoding on thousands of small and wide points. GMP/UBSan builds separately verify chart and wheel identities, including cache-hit execution (s=840 prime N, 93 hits on 96 unordered charts).

## 6. Benchmarks (eight workers)

Matched 120-bit N=745720648170619433416686515192519801, s=F45, exact factors 669348009120534101 and 1114100046626615701.

| Engine | seconds | canonical charts | basis builds | rows |
|---|---:|---:|---:|---:|
| fresh control | 17.0399 | 51250117 | 51811584 | 259355440029 |
| orbit basis | 22.8794 | 78685270 | 5779535 | 398184480488 |
| projected orbit | 17.6113 | 78122240 | 4882640 | 382313848878 |
| chart-order basis cache | 16.3331 | 50935710 | 13606955 | 257761635098 |
| chart-order direct projection | 13.4349 | 49284141 | 49284141 | 245757684309 |
| chart-order projection cache | 16.0914 | 51111780 | 13050179 | 254873443478 |
| fast orientation/residue | 13.8634 | 50648455 | 50648455 | 253440604922 |

Previous established support-only trial was 14.2556 s. Grouped orbit construction is ~16 member charts per basis in the projection engine but changed the order, reaching the factor later. Direct projection has no large cache allocation. Basis and frame caches used 805,306,368 and 2,147,483,648 bytes respectively; frame caching reduced construction counts without improving elapsed time. Projected orbits deduplicated 1,450,268 phase progressions. Counts include thread-stop variation; timing values are measured single runs, not statistical speed guarantees.

A fixed 8,000,000-visited-unit-chart prefix used exactly 7,923,957 canonical charts in each case: control 2.71006 s, projection 2.65438 s, fast projection 2.38951 s. The rows vary slightly due to orientation, not traversal. Fast projection improved this finite workload by 11.8%; full factor-to-stop run did not beat simpler projection. No factor found on the restricted prefix is expected, not a primality assertion.

Pure direction-first:
- Matched 108-bit N=241405684499497961147117463553673, F43: centered 1.94273 s, direction-first 10.3785 s, optional shell/shortest screen 13.5403 s. Direction traversal was much later.
- Fresh independent 112-bit N=3635109094984246456583362077846829, same prime scale F43: centered 15.8262 s, direction-first 2.26563 s (setup 0.04105 s), 50,619,915 visited direction hypotheses. Verified factors 53074979988099911 and 68490070006607339. Only N, scale and eight workers passed to binaries. Same generator as previous trials, k=1, no intentional smoothness, close-factor or phase selection. 6.99x on this instance, not a universal speedup.

A 90-second capped replay of the established 124-bit direct fixture with the basis-free solver timed out (exit 124, no factor output); the old chart-based solver had solved it in 154.378 s. This is a censored timing, neither a new width record nor proof of a slower complete run. The previous 124-bit direct and 296-bit relation milestones remain separate. We have not achieved a general 256-bit direct inverse in seconds. The next structural question is whether a direction-level phase can be propagated across scales without searching the entire direction ellipse or every bounded J progression. For composite scales, the valuation/nonunit cases must be derived before extending the prime-only enumeration.

# Exact periodic discriminant strings, completed-square phases and curve projections
2026-12-08 — follow-on to EXACT_SAME_CHART_QUADRATIC_LIFT_2026-12-08.md. Preserve the independently seeded factors and do not treat repeated projections of the same product constraint as independent information.

## 1. Periodic string and nonredundant modular intersection

For each affine lifted chart, the discriminant string is exactly

    D(k)=D0+k*d+s^2*k*(k-1).

For every positive modulus m,

    D(k+m)-D(k)=m*(d+s^2*(2*k+m-1)).

Therefore square-residue admissibility has period m (not necessarily minimal period). Precompute a bit pattern for each initial pair (D0 mod m,d mod m) at a fixed curvature s^2. Generate using only modular additions. Repeat the pattern in a 128-bit register to expose any consecutive 64-position window by a shift. For m<=64 a maximum starting phase m-1 plus 64 bits fits. Intersect masks for 64,63,55,17,19, pairwise coprime; this is equivalent to square admissibility modulo their product 71,628,480, without building the product-length period table. Each square-residue test is necessary, not sufficient for an integer square, so exact square/root divisibility and original factor product remain mandatory. Negative D also rejected exactly.

For a survivor at offset k, evaluate full D directly by the string jump above, and B(k)=B0+k*b1. No intermediate exact full-width rows need to be evaluated. Tiny row ranges may be cheaper using the previous scalar modulo-64 route; measured default threshold <=12. That preserves completeness but changes the count of exact square-root evaluations compared with pure full-wheel filtering.

The same CRT principle means residue square admissibility mod 1080 equals the intersection of mod 8,27,5, as confirmed by exhaustive residues. It does NOT mean the new moduli are physical pentlet clocks; that geometric mapping remains to be demonstrated. Do not count repeated tests on overlapping clock divisors as independent information.

## 2. Completion of the square modulo an invertible odd period

If gcd(2s,m)=1, define

    h=(d-s^2)*(2s^2)^-1 mod m,
    e=D0*(s^2)^-1-h^2 mod m.

Then D(k)*(s^2)^-1=(k+h)^2+e mod m. Because multiplying by an invertible square preserves square admissibility, tabulate a single pattern per e, use phase h to select its window. This reduces the seed-table dimensionality from two to one, allows larger coprime odd composite periods, and combines their prime constraints without redundancy. Singular periods remain in ordinary two-seed tables. A grouped implementation uses up to two invertible odd moduli <=4096 and disjoint singular periods <=64, plus the 64-period lane, all chosen from s with no true factor input. This alternative excludes more exact roots on some fixtures, but table setup and random accesses can outweigh the savings; it is not the universally fastest method.

## 3. Same chart, cheaper exact seed setup

A unit residue a determines b=N/a mod s. Mark all nonunits using the prime divisors of s, in bounded chunks. For each chunk of units build prefix products P_i, invert their total once, and reverse multiply to extract every unit inverse. This is valid over a composite modulus because each factor is a unit; no giant inverse table. Keep ascending residue order. Nothing about the unknown factors is supplied.

Only N mod s^2 is needed for alpha=(N-ab)/s * a^-1 mod s. Write N=n2+s^2*nq with 0<=n2<s^2. Then (n2-ab)/s is integral and congruent to (N-ab)/s modulo s.

For row origin (x0,y0) and direction v, C=(P*Q-N)/s^2 can be seeded equivalently as

    C=x0*y0+(a*y0+b*x0+(a*b-n2)/s)/s-nq.
    B=(a*v_y+b*v_x)/s+x0*v_y+y0*v_x.

This uses guarded native-width operations for the inner quotients. All divisions integral by the lifted congruence and tangent incidence; direct checked version recomputes original coefficient expressions. Use 64-bit dot/determinant for reduced two-dimensional basis under bounds s<2^29, and 128-bit discriminant products/jumps. Prior fixed-width proof extends: N<s^4, reduced vectors <=s, |P|,|Q|<4s^2 on row-box origins, |B|<8s^2, |C|<17s^2, |D|<132s^4; bound s<2^29 keeps these inside signed 128-bit. Signed native-width seeds also within bounds (17s^2<2^63). Output acceptance evaluates the original product exactly. Higher widths require further guarded extension or arbitrary-precision arithmetic.

## 4. Diamond bounds and true curved projection

For actual factors in the declared balanced interval P_l<=p<=P_h, q=N/p. In inverse chart row coordinate k, let epsilon=det(u,v)/s=+/-1, A=epsilon*v_y, B=-epsilon*v_x, C=-A*a-B*(b+s*alpha). The exact row readout is

    s^2*k=A*p+B*q+C.

This A,B,C terminology is local to projection, not the quadratic coefficients of section 3. Set S=p+q and T=q-p. Then

    2*s^2*k=(A+B)*S+(B-A)*T+2*C.

For integer factors, S ranges from ceil(sqrt(4N)) to P_l+floor(N/P_l), and T from ceil(N/P_h)-P_h to floor(N/P_l)-P_l. These intervals follow from monotonicity on p<=sqrt(N). Taking linear min/max over their rectangle yields an exact containing row interval. Intersect it with the original quotient-box row interval for each reduced basis orientation; choose the shorter orientation.

For a sharper bound, over *integer* p in [P_l,P_h], the projected curve is f(p)=(A*p+B*N/p+C)/s^2. If A and B have opposite signs or either is zero there is no interior stationary extremum. If same sign, the only possible stationary point is sqrt(B*N/A). Thus for integer p, extrema attained at one of the endpoints or floor/ceil of that point when in range. Ratio |B|/|A| outside [1/2,1] has no stationary point in the permitted interval. For interior possible point, exact floor sqrt of floor((|B|*N)/|A|) computed without oversized product by N=quotient*|A|+remainder, then multiply quotient and remainder by |B|<=|A|. Evaluate f at these few positions using exact rational floor/ceil and intersect row bounds. This is complete, including negative projection directions and noninteger q; actual factors are a subset of the rational curve on integer p. No factor or hidden phase input. A smaller row candidate count does not guarantee speed because per-chart extrema cost setup.

## 5. Independent tests

iam_discriminant_period_curve_2026_12_08.py: 700 exact period identities up to 512-bit coefficients; 44,800 row masks; 24,512 completed-square phase checks; all 1,080 master-period residue tests; 350 batched inversions (19,656 individual inverses); 1,000 exhaustive integer-curve extrema comparisons and 311 factor points; 720 true-factor projection memberships up to 512 bits. The last membership checks do not discover wide factors. C++ CHECK_CHART and CHECK_WHEEL versions independently tested all masked rows on matched 32-64-bit direct fixtures; recovered valid factors.

## 6. Controlled comparison

All methods receive identical N and s; sequential runs after wider collector ended. One measurement per method (no statistical scaling claim). New variants use batch inverse/modular seed setup and periodic filters; both clipped variants add exact geometry. Sample previous and new times:

| Width | Original s | Wheel s | Diamond s | Curve s |
|---:|---:|---:|---:|---:|
|80|0.446626|0.0682932|0.0711935|0.0970892|
|96|5.60139|0.878878|0.932608|1.20302|
|100|18.6409|2.36094|2.5627|3.12205|

At 100 bits, original 2,168,212,311 row hypotheses and 889,276,383 exact root tests; wheel same row domain (evaluates only selected candidate roots), 38,486,847 exact root tests; diamond 1,485,538,503 rows, 27,537,365 roots; exact curve 1,169,363,512 rows, 23,714,130 roots. Wheel is ~7.90x faster than original in this controlled run. Distinct probe results before full control are preserved separately. Completed-square group test on 100 bits had 11,941,772 root tests, but slower 4.30597 s vs then 3.11148 s for wheel during wider run. The new wheel and two exact clips are alternatives, not independent constraints to count repeatedly.

## 7. New independent direct capability

Fresh fixed-seed balanced inputs, N-only denominator choice: first Fibonacci denominator whose square exceeds Q_h, then at most two further steps while s<2^29. Diamond path selected from earlier concurrent probe; isolated control subsequently shows simple wheel faster on matched 96/100. Do not claim universally optimal selection.

| Width | N | Factors | s | Engine s |
|---:|---|---|---:|---:|
|104|12560265587550758570721125368711|3309607719422003 × 3795091942118237|267914296|34.6042|
|108|241405684499497961147117463553673|13805698234401251 × 17485945324949923|433494437|65.6091|

108-bit fresh case: 191,337,920 unit charts; 68,403,990,322 clipped row hypotheses; 1,149,640,658 actual exact root tests, 1,162,828,334 64-row masks. Both outputs checked against original independently generated factors and exact multiplication/primality tests. This is the direct geometric path, not the separate 296-bit relation collector. The exponential residue search and fixed-width guard remain real limitations; no inference of direct 256-bit capability.

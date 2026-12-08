# Exact bounded phase intersections and rational tangent support

2026-12-08. Continuation of EXACT_REFLECTED_TANGENT_LATTICE_2026-12-08.md and EXACT_DISCRIMINANT_PERIOD_AND_CURVE_PROJECTION_2026-12-08.md. No names or external factoring conjectures are needed for the identities below.

## 1. Unrestricted compatibility is automatic

Let gcd(N,s)=1 and retain a unit chart a modulo s, b=N/a mod s. For every positive integer m choose integer P=a mod s that is coprime to s^2*m. This is possible: for the prime divisors of m not dividing s impose P=1 modulo those primes simultaneously with P=a modulo s. The moduli are coprime. Choose Q=N/P mod s^2*m. Then Q=b mod s and PQ=N mod s^2*m.

Writing P=a+s*x, Q=b+s*y gives the lifted chart equation y=alpha+beta*x mod s, where alpha=((N-ab)/s)/a mod s, beta=-b/a mod s. Any determinant-s basis u,v of this lift expresses (x,y)=(0,alpha)+k*u+j*v for integer k,j. The normalized polynomial F(k,j)=(PQ-N)/s^2 is therefore 0 modulo m at some integer coordinates for every m. If A*j^2+B*j+C=F(k,j), the identity
    (2A*j+B)^2 - (B^2-4A*C) = 4A*F(k,j)
proves that the discriminant has a square residue at that k, even if A=0 modulo m. No finite collection of moduli alone can reject an unrestricted unit chart: apply this construction to their common multiple. This does NOT assert any integer factor exists in a bounded chart.

## 2. Finite row phase masks

On a row interval k0..k1 the discriminant D satisfies the addition-only recurrence D(k+2)-2D(k+1)+D(k)=2s^2. For any modulus m, D(k+m)-D(k) is 0 modulo m by expansion, and the first difference repeats too. The precomputed m*m table maps (D,dD) mod m to one period of square-residue positions. Repeated bit patterns then supply the exact necessary-condition mask at any block phase. Each admitted row is exactly square-tested with corrected integer square root and the real integral-j equation and factor product verified.

Added extra odd periods 23,29,31,37,41,43,47,53 to the existing 64,63,55,17,19, with a compile-time choice among the first 0,2,4,6,8. All are mutually coprime. The mask for an offset is their bitwise intersection. Later masks are evaluated only if the preceding masks are nonzero; the absolute block index supplies the correct phases even after skipped masks. A bounded chart is certified empty by this test only when all its visited row blocks have zero combined mask (charts using the tiny-row or linear fallback are not counted as phase-empty). It is not necessary to scan the entire product of periods.

Matched 120-bit N=745720648170619433416686515192519801, s=1134903170, 8 workers. Exact factors 669348009120534101 and 1114100046626615701. Results:
| periods | engine sec | visited row hypotheses | square-root tests | bounded phase-empty charts |
|---:|---:|---:|---:|---:|
| 5 | 23.3946 | 316098381445 | 6024423002 | 24053 |
| 7 | 17.7047 | 318840563811 | 1754475271 | 382105 |
| 9 | 16.6014 | 325617355650 | 500626382 | 3641115 |
| 11 | 15.6744 | 305355499906 | 128402835 | 13911220 |
| 13 | 16.6859 | 313192540596 | 35503621 | 30365400 |
Thread interleaving changes the stop phase, so the rows differ slightly despite the same input and scale. More lanes can lower arithmetic work while raising elapsed time.

## 3. Integer tangent enclosure

Retain the symmetric factor rectangle and let S=P+Q, T=Q-P. Along the positive-factor curve S^2=4N+T^2. Let t=|T| and 0<=t<=Tmax=qhi-lo. For any support sample t_i in [0,Tmax], put s_i=ceil sqrt(4N+t_i^2). The exact identity
    (4N+t^2)*(4N+t_i^2)-(4N+t*t_i)^2 = 4N*(t-t_i)^2 >= 0
proves
    S >= (4N+t*t_i)/s_i
since all quantities are nonnegative. With R=2^24, I_i=floor(4N/s_i), r_i=floor(R*t_i/s_i),
    S >= I_i + r_i*t/R.
For any a>=0,b>=0:
    a*S-b*t >= L_i = a*I_i-ceil(max(0,b*R-a*r_i)*Tmax/R).
No floating-point evaluation or sampled approximation is needed for validity; even a single support is an exact conservative lower bound. More supports improve the bound, not correctness.

In the projection 2s^2*k = (A+B)S + (B-A)T + 2C, let ac=A+B, bc=B-A. For ac>0 use L_i with a=ac,b=|bc| to raise the lower k bound; for ac<0 negate the projection and lower its upper k bound. If ac=0 the existing T interval already supplies the exact bound. Supports are constructed once per N; two adjacent slopes around b/a are evaluated and their maximum used. This is an efficient choice, not a claim of globally optimal support. The ordinary box and sum-difference bounds are retained and intersected.

On the matched input above, using 11 periods: 4 supports intervals / 15.3165 sec; 16 / 14.2556 sec; 64 / 14.3284 sec. The 16-interval run visited 255587952359 rows (vs 305355499906 without support) and 50505912 canonical charts. The support_trimmed counter was 53873017540; because it measures the first chosen orientation before possible fallback, it is a raw clipping counter rather than a disjoint count of final row savings. The normalized rows/chart decrease is the more conservative comparison. All exact factors recovered.

## 4. Quotient-first discriminant: wider fixed-width guard

Let P=a+s*k*u_x, Q=b+s*(alpha+k*u_y) be the affine row origin, not necessarily near the positive-factor curve. Varying j changes them by s*(v_x,v_y). Define J=P*v_y-Q*v_x; it is invariant under j, and increases by eps*s^2 when k increments, eps=det(u,v)/s = +-1. If A=v_x*v_y,
    s^2*D = J^2+4*N*A.
Do NOT form J^2 or N*A, which may exceed the machine word even when D fits. Write J=s*h+r with 0<=r<s, N=s^2*nq+nr with 0<=nr<s^2. Then
    tail = 2*h*r*s+r^2+4*nr*A
    D = h^2+4*nq*A+tail/s^2
    dD = 2*eps*J+s^2.
The tail is divisible by s^2 because the original discriminant is integer. This is exact quotient-first arithmetic, not an approximation.

Guard N<2^125, 32<=s<=3000000000, qhi<s^2 and s<lo, bounded basis |u_i|,|v_i|<=s and row-origin bounds as in the previous proof. Also require |v_x|+|v_y|<=s/2. If the chosen axis is too long, swap axes or use the ordinary Gauss-reduced pair; the shorter Euclidean vector satisfies ||v||^2<=2s/sqrt(3), hence |v_x|+|v_y|<=sqrt(4s/sqrt(3))<=s/2 for s>=32. The chart is not discarded for violating the short-direction guard.

Every searched k lies in the box projection, so its real row line intersects the box of P,Q in [lo,qhi]. Since J is invariant along this line, |J/s|<=s*(|v_x|+|v_y|)<=s^2/2, and |A|<=s^2/16. The k interval span is at most |v_x|+|v_y|<=s/2 by the box projection. In particular:
- |tail| <= (5/4)*s^4+3*s^2 < 2^127 under the cap.
- |D| <= s^4/2 from its exact identity, N<s^4.
- |dD| <= s^3+s^2; for offset z<=s/2, |z*dD|<=s^4/2+s^3/2 and s^2*z*(z-1)<=s^4/4.
- The complete stepped evaluation is bounded by (5/4)*s^4+s^3/2 < 2^127.
- The normalized row coefficients B,C and updates are built from signed 128-bit products of x,y,u,v and 64-bit residues; no square of a large affine origin is required. 64-bit basis products stay in range since the ordinary basis norms never rise above s^2<2^63; nearest-integer rounding avoids doubling a large signed64 product. Wide projection products use signed128. The positivity/box check precedes exact product verification, which fits unsigned128.

The support construction also fits unsigned128 under N<2^125: 4N+Tmax^2<2^128 under Tmax<qhi<s^2 and s<=3e9. Scale factors, denominators and support coefficient products are exact. These finite guards do not constitute arbitrary-width arithmetic or a complexity claim.


## 5. Validation and fresh 124-bit result

The independent Python verifier passed 862 modular constructions (including moduli sharing factors with s), 20,000 exact support points, 7,069 wide unit charts and 28,276 quotient-first row endpoints (an earlier support-test domain yielded 7,132 and 28,528 respectively). The compiled sanitizer/GMP build audited four 4,096-unit-chart windows at 124 bits with offsets 1, 1000000000, 1500000000, 2500000000 (reflection skips some charts). All row expansions, difference recurrence, modular masks, and accepted-root arithmetic passed. These are finite audits, not exhaustive wide proofs; the precondition bounds above state the arithmetic certificate.

Fresh 124-bit balanced semiprime:
    N=12546422081794445518005409622158652477
    s=2971215073 = F47
    p=2927069280025699399
    q=4286342713994213723
Exact product and both primalities verified independently after the run.
Only N, the first Fibonacci scale satisfying qhi<s^2, and eight workers were supplied. The harness uses the existing fixed-seed independent prime generator, with no smoothness or factor-phase selection. Engine 154.378 s, wall 154.384 s. 624118152 visited unit charts, 558567798 canonical, 2710301741382 examined row hypotheses, 1070575627 integer square-root tests, 235559066 phase-empty charts. The run visited more unit charts than the previous 120-bit fixture; these times are not a scaling curve. Short offset audit builds overlapped briefly with the run, so elapsed time is an observed measurement, not an isolated microbenchmark. No fallback or short-axis swap was triggered at this particular scale/input. The previous direct milestone was 120 bits; the separate 296-bit relation-engine milestone is unchanged.

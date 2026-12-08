# Exact Fibonacci phase seam intersection

Follow-on to the dual residual product and previous canonical word shadow navigator. The two factor seed components remain independent. This is a blind finite geometric inverse and an audit of phase priority; not a claimed general complexity improvement or a solution of phase selection by algebraic identity alone.

## 1. Adjacent-scale seam with both carries

Let N=pq, p<=q<2p. Take r=F_(m-1), s=F_m, t=F_(m+1)=r+s, epsilon=(-1)^m. Then r*t-s^2=epsilon. At scale s, define independent centered integer residuals e=s*a-r*p and f=s*b-r*q. At scale t, define E=t*A-s*p and F=t*B-s*q. The new seeds A,B need not equal a,b; their integer carry differences are retained.

    sE-te = st(A-a)+epsilon*p
    sF-tf = st(B-b)+epsilon*q

Thus

    p = epsilon*(sE-te) mod st
    q = epsilon*(sF-tf) mod st.

This is exact, including carry boundaries: do not reset both seeds to a common carry. Choose st > floor(N/ceil(sqrt(N/2))), so both factors are in (0,st). These seams then reconstruct the unique positive factor candidates from any compatible residue pair. Also gcd(s,t)=1 and s^(-1) = -epsilon*s (mod t), which identifies the ordinary two-scale CRT coordinates with signed Fibonacci residual orientation. For nonadjacent, coprime Fibonacci denominators, ordinary CRT still applies; the adjacent unit-determinant seam is the special inexpensive case.

The known scalar gives e*f=epsilon*N (mod s), E*F=-epsilon*N (mod t), not the actual integers e*f or E*F. These congruences alone leave every unit choice of one factor residue admissible in that modulus. Dependence is not disguised as extra phase information.

## 2. Exact two-scale curve intersection

Set P_l=ceil(sqrt(N/2)), P_h=floor(sqrt(N)), Q_l=ceil(N/P_h), Q_h=floor(N/P_l). Assume gcd(N,st)=1; a proper nontrivial gcd factors N directly. Enumerate first-chart unit residue pairs (a,b), a*b=N (mod s), and second-chart pairs (c,d), c*d=N (mod t); one component is proposed and the other is determined by modular inverse. Reciprocal units can be generated in linear-size batches using a prefix product and one inverse (plus unit marking).

Write i=s^(-1) mod t. In the second-chart plane define points

    x=i*c mod t, y=i*d mod t

whose product modulo t is i^2*N. For a first-chart pair, a compatible factor pair has

    p=a+s*((x-i*a) mod t)
    q=b+s*((y-i*b) mod t).

The integer bounds P_l..P_h and Q_l..Q_h give contiguous quotient intervals; translating by i*a or i*b modulo t may split each into two disjoint intervals. Inside each rectangle the modulo lift is affine, so p=a+s*(x+dx) and q=b+s*(y+dy) with fixed signed offsets. A tree partitions the second-chart points into disjoint spatial nodes. Clip each node's coordinate rectangle to the query rectangle. If p0,p1,q0,q1 are the corresponding endpoint ranges, reject the node whenever

    p0*q0 > N or p1*q1 < N.

The monotonicity is exact for positive factors. At leaves, check p<=q and p*q=N. No floating point is used in the geometry or acceptance. Every true balanced factor pair occurs in its two native residue channels. Since CRT is bijective, distinct pairs of unit residue hypotheses give distinct reconstructed (p,q) in [0,st)^2. The disjoint rectangle split and disjoint tree leaves do not revisit any candidate factor pair.

Optional complementary diamond bounds: precompute min/max of x+y and y-x for the points in a node. Translate those intervals to S=p+q and D=q-p, and intersect with bounds from the clipped axis rectangle, including D>=0. Then reject if S_min^2 > 4N+D_max^2 or S_max^2 < 4N+D_min^2. One can split the tree in the sum/difference axes rather than x/y. This is safe using nonnegative S,D and the identity 4N=S^2-D^2. It uses existing paired components more tightly, but it is not an independent modular congruence.

The exact unit-determinant seam and all reconstructed pairs are independently checked by the small public verifier. 100 exhaustive charts, 45,168 unique CRT pairs, all seam and brute-factor-set equalities passed.

## 3. Blind finite tests

Private executable source fibonacci_phase_join.cpp and fibonacci_phase_diamond.cpp; configuration harness and raw logs archived in compute repo. The only solver inputs are N and the two moduli selected from N and the chosen experimental mode. Fresh balanced (not deliberately close or smooth) semiprimes. Adjacent charts begin at the first pair whose product exceeds Q_h; offsets choose larger pairs. Asymmetric charts use coprime Fibonacci denominators near N^(1/6), N^(1/3), with exact bound checks. No factor information supplied. All runs passed.

One matched comparison with a single-chart exhaustive quotient scan in the same first-chart residue order (seconds; single runs amid a concurrent workload):

| Width | Single-chart time | Two-chart time | Single quotient checks | Two-chart leaf sites |
|---:|---:|---:|---:|---:|
|48|0.00785|0.00471|3074331|122456|
|56|0.03407|0.01019|17122354|484839|
|60|0.44008|0.03057|214529605|3129547|
|64|0.59611|0.08250|290960069|4252687|

Loop and tree visits are additional to leaf site checks; these counts are not identical kinds of work. The standalone join recovered an 80-bit case in 5.001 s (adjacent offset 1). A separate 80-bit case tested diagonal bounds and splitting: the latter reduced 338,909,897 leaf tests to 260,966,058, and 224,558,953 tree visits to 192,843,937, but wall-clock engine time rose from 7.34 to 8.19 s. Keep the original mode as the practical default; the stronger geometry is optional. Asymmetric chart setup was more costly on these finite test widths. No proven asymptotic improvement is asserted: building the second-chart plane takes O(t) space and work before tree construction, and the number of curve-node intersections depends on the distribution of actual points. Both scales grow exponentially in bit width. This is not a replacement for the existing 264+ bit relation solver.

## 4. Phase-address density vs distinct-hypothesis rank

At s=first Fibonacci denominator >=2*(floor(N^(1/4))+1), there are signed phase addresses M=e*f spaced by s. Most small |M| addresses correspond to more admissible unit residue pairs than extreme |M| addresses. Merely ranking the true factor by the magnitude of its phase can mistake a density effect for a search advantage.

For each of 160 fresh balanced semiprimes at widths 48,64,128,256, use known factors ONLY in the audit to compute the true residual magnitude. Sample 1024 uniform unit residues e for the same N and s and reconstruct f=epsilon*N/e mod s (centered); use empirical midrank among sampled magnitudes as the distinct-hypothesis rank. A separately drawn random unit gives a null control. No factor information is used to select the chart. See the complete Python audit and raw result.

| Width | True median magnitude / floor(s/2)^2 | Median hypothesis rank | Null median hypothesis rank |
|---:|---:|---:|---:|
|48|.17292|.47583|.48486|
|64|.17587|.47778|.52441|
|128|.22948|.58008|.45654|
|256|.21892|.56006|.50684|

Magnitude fraction approximates address rank (the progression is uniformly spaced); hypothesis rank accounts for multiplicity. The median magnitude is small, but the actual unit hypothesis ranks show no consistent advantage over the matched null sampling. No statistical significance or universal equidistribution is claimed. Under an idealized independent continuous uniform model for normalized residual magnitudes U,V in [0,1], P(UV<=z)=z*(1-ln z) for 0<z<=1. Thus a low median product is expected without factor-specific information; the matched modular audit is the more relevant finite test.

The current N-only route is exact two-scale incidence, not an unexplained phase prediction. The larger unresolved question is whether native geometry supplies a *new independent* relation that avoids enumerating essentially all modular unit addresses or their equivalent work.

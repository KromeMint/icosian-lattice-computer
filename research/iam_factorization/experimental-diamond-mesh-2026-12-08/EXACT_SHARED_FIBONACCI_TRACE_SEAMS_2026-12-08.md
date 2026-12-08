# Nonadjacent Fibonacci seams, shared-modulus kernels and trace projections

Follow-on to EXACT_FIBONACCI_PHASE_SEAM_INTERSECTION_2026-12-08.md. This derivation preserves the two independent factor seeds; scale transport is not counted as independent information. It gives a general seam, the exact overlap kernel, a complementary golden trace pair and a streaming shared-chart curve join.

## 1. General seam

Let r=F_(m-1), s=F_m, u=F_(n-1), t=F_n, n>m. For each integer v independently (in factoring v=p or q), choose the centered residuals

    e=s*a-r*v, E=t*A-u*v.

The carry A-a is retained. Expansion yields

    sE-te=st(A-a)+D*v, D=t*r-s*u=(-1)^m F_(n-m).

The determinant identity follows by advancing the recurrence in n: D at n=m is zero, at n=m+1 it is Cassini's sign, and D obeys the Fibonacci recurrence. The residues are unit-coordinate transforms because consecutive Fibonacci numbers are coprime. The shared modulus g=gcd(s,t)=F_gcd(m,n) follows by the Euclidean index recurrence for Fibonacci numbers. Thus coprime Fibonacci denominators have D invertible modulo st, but arbitrary nonadjacent charts need not.

Set L=st/g, H=(sE-te)/g, d=D/g. Then

    H = L(A-a)+d*v.
    H = d*v (mod L).

The seam alone has a kernel of size h=gcd(d,L). An admissible H is divisible by h, and the corresponding v is determined only modulo L/h:

    v = (H/h)*(d/h)^(-1) (mod L/h).

Do not confuse cancellation of the shared denominator with invertibility of the reduced determinant. Example: m=6,n=18: s=8,t=2584,g=8,D=144,L=2584,d=18,h=2. The residual seam leaves a twofold residue ambiguity; retaining the original chart coordinates restores the information. For arbitrary integer v, the original residuals give a0=-r^(-1)e mod s, b0=-u^(-1)E mod t. Require equality mod g, and CRT then uniquely joins them modulo L. The two factor carries and two factor residues are separate throughout.

## 2. Trace/antitrace complementary golden channels

Write phi^m=r+s*phi, psi^m=r+s*psi, psi=1-phi. Their sum and normalized difference are L_m=2r+s and F_m=s. These are complementary (sum and difference) projections of the two embeddings, not a claim of a physical 600-cell clock identification. The exact identities are

    L_m^2 - 5 F_m^2 = 4 (-1)^m,
    F_(2m)=F_m L_m.

For s=F_m, t=L_m and the respective numerators r=F_(m-1), u=L_(m-1)=2s-r, one obtains

    D=t*r-s*u=2(r^2+rs-s^2)=2(-1)^m,
    u^2+ut-t^2 = -5(-1)^m.

Since gcd(r,s)=1, gcd(s,t)=gcd(s,2) is 1 or 2 (2 iff 3 divides m). If g=1, s,t are odd and 2 is invertible mod L=st. If g=2, D/g is a signed unit, invertible mod L=st/2. Thus the trace seam has h=1 always. Each of the two independent factor residual products obeys the scalar congruence in its own chart:

    e_p*e_q = (-1)^m N (mod F_m)
    E_p*E_q = -5(-1)^m N (mod L_m).

These are congruences, not known integer products or independently known phases. The modulus L of the joined factor residues is lcm(F_m,L_m), not blindly their product.

## 3. Shared-phase incidence without duplication

For N=pq with gcd(N,st)=1, choose the first-chart pairs (a,b) of units satisfying ab=N mod s and second-chart pairs (c,d) satisfying cd=N mod t. They can join only when a=c mod g. Then b=d mod g follows from the inverse relation (over the unit group mod g). Define s'=s/g,t'=t/g and i=(s')^(-1) mod t'. Write a=a0+g*A,c=a0+g*C and b=b0+g*B,d=b0+g*D. Then

    p=a+s*((i*C-i*A) mod t')
    q=b+s*((i*D-i*B) mod t').

The same exact curve clipping from the adjacent seam applies in this reduced second-chart plane. Iterate a0 over unit classes mod g only. Generate compatible second-chart entries just for that class, build a spatial tree, intersect with the first-chart queries within the class, then discard it before the next group. No global second-chart point table is required.

There are phi(s)*phi(t)/phi(g)=phi(L) compatible pairs in total (here phi(n) denotes the number of units modulo n, not the golden ratio). Reduction of units mod a divisor is surjective, with uniform fibers. Each compatible pair corresponds to one unit p mod L, and q is then fixed by N/p mod L. Thus no overlap is counted twice, and every admissible paired unit residue is retained. The common classes each contain exactly phi(t)/phi(g) secondary points. The implemented point/tree storage scales with the size of one such class, plus the primary class and unit-mark arrays of length t/g and s/g. This is a memory reduction relative to storing the full parent table for a shared chart; it need not reduce total time.

The group generator marks exclusions for each prime dividing its modulus that does not divide g. For c0 a unit mod g, excluded k obey k = -c0*g^(-1) mod p. Then generate the unit residues c0+g*k and their paired inverses via a prefix product and a single inversion per class.

## 4. Verification and blind experiments

Public verifier: iam_fibonacci_shared_seam_2026_12_08.py and results. Tested 1,200 nonadjacent and 1,200 Fibonacci/Lucas seam identities for integers up to 512 bits. 69 tested nonadjacent cases had h>1; all were restored by retaining both original residues. 391 trace cases had shared modulus two, all trace cases h=1. Exhaustive audit of 27 small charts, 24,080 unique compatible CRT pairs, passed exact unit-hyperbola set equality.

Private streaming solver and harness: fibonacci_overlap_join.cpp, benchmark_overlap_join.py. Same fresh matched balanced inputs in each mode; charts chosen from N alone by a heuristic estimate of table build and tree-query cost. Two cases per width through 72, one at 80. Median engine times for the two smaller-width cases and individual 80-bit times (seconds; concurrent workload, not clean timing distributions):

| Width | Adjacent | Nonadjacent coprime | Shared | F/L trace |
|---:|---:|---:|---:|---:|
|48|.00147|.00210|.00243|.00288|
|56|.02185|.01630|.01710|.01072|
|64|.07010|.10118|.09387|.33122|
|72|1.09326|.42433|.54116|.32020|
|80|11.0317|6.49626|10.2070|8.9872|

All factored exactly. Nonadjacent is beneficial on some inputs, trace on others; no universally superior chart found. The cost model was experimental and not fitted to unknown p or q. The new solver remains smaller-width geometry, not the 280-bit relation collector.

Forced large-overlap streaming test, 72-bit N=2780248794608701335761, m=27,n=36, g=34. Total second-chart unit points 4,396,032; one shared-class tree at most 274,752 points (16-fold reduction relative to full table). The solver visited 14 of 16 possible classes before exact recovery, 1.09319 s. Compared with the previously selected adjacent chart (1,742,400 points; .94156 s) this puts much less memory under a single tree but is slower on this case. This is precise overlap accounting, not an independent information gain.

## 5. Status

Nonadjacent transport requires determinant kernel accounting. The complementary trace seam is always invertible on its true joined modulus. Both now have an exact reconstruction and streaming blind search. Selecting a small set of true product phases from N alone remains unsolved; no claimed asymptotic improvement.

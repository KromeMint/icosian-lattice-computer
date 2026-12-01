# IAM Euclidean Clifford ledger
Research branch: research/iam-pentlet-native-clocks
Scope: exact algebraic certificates on the H24 circulation residual and the collective planar-response diagnostic. Entries are mathematical, not claims of physical force dynamics.

## C1. Original H24 residual (8 dimensions, 4+4 parity)
Reference: IAM_Clifford_second_order_holonomy_verify.py.
- Three symmetric grade-one generators Gamma_i satisfy {Gamma_i,Gamma_j}=2 delta_ij I (Euclidean Cl(3,0), positive-square convention).
- For imaginary golden vector u, Gamma(u)^2=|u|^2 I. The commutator is 2 J0 Gamma(u cross v).
- Bivector quaternion units L_i=-Gamma_j Gamma_k for cyclic i,j,k satisfy L_i^2=-I, L_i L_j=L_k.
- Volume J0=Gamma_1 Gamma_2 Gamma_3 satisfies J0^2=-I, commutes with Gamma_i, and exchanges parity.
- P0 (signed edge parity) satisfies P0^2=I and anticommutes with all odd grades; it commutes with even grades.
- The two signed native quaternion actions U(g), V(g) commute; the second uses golden conjugation. E(g)=U(g)V(g), and both send the central antipode to -I.
- P0 is a grading involution, not a fourth generator inferred from dimension alone. It anticommutes with the three Gamma_i and has positive square; adjoining it gives an exact Cl(4,0) representation.
- Omega=J0 P0 is the product of those four generators. It is symmetric in the original Gram, squares +I and anticommutes with the other four. All 25 anticommutators of (Gamma_1,Gamma_2,Gamma_3,P0,Omega) passed; their five-generator volume is +I. This is a Cl(5,0) representation (not faithful to the full algebra, and not five independently derived geometric directions). Reference: IAM_Euclidean_Clifford_extension_verify.py.

## C2. Native grade / scale response
References: IAM_dual_carrier_grade_one_verify.py, IAM_dual_carrier_tetrahedral_holonomy_verify.py.
- Gamma(Im g)=J0[U(g)-U(g^-1)]/2.
- Thirty H4 pure unit directions exchange the two exact dual 120-cell carriers.
- Native H10 and its shadow h^3 satisfy Gamma(Im h^3)=phi Gamma(Im h). Equal uniform scale multiplies grades 1,2,3 by phi,phi^2,phi^3 respectively.
- Four coherently oriented exceptional H6 imaginary axes have squared norm 3/4 and mutual dot -1/4. For distinct triples, the alternating grade-three product is +/-J0/2.
- Balanced planar tensors Q_i=(I-n_i n_i^T)/2 are symmetric projectors scaled by 1/2, not Clifford generators. Their noncommuting products and reversal skew should be recorded separately.

## C3. Planar perpendicular transform
References: IAM_dual_carrier_perpendicular_readout_verify.py, IAM_dual_carrier_clifford_ledger_verify.py.
- Let J act at each H6 face as cross product with twice its imaginary axis. On the responsive 40-plane J^2=-3I and J^T=-J. J/sqrt(3) is an exact quarter-turn.
- Polar antipodal inversion P is symmetric, P^2=I, PJ=-JP.
- e1=P and e2=JP/sqrt(3) are symmetric positive-square anticommuting generators of Euclidean Cl(2,0); e1 e2=-J/sqrt(3).
- Both generators preserve the exact 8-dimensional hidden kernel of the collective phase response (4+4 parity). A third independent geometric generator has not been established there.
- sqrt(3) normalization is an extension of Q(phi); unnormalized J and JP satisfy exact golden-field arithmetic identities.
- Residual readout C (rank 8) obeys CJ=KC. K^2=-3I and K anticommutes with signed residual parity A0.
- K=-J0(Pi_+ +3 Pi_-) using the original edge parity convention, where Pi_+,Pi_- are the residual parity projectors. CC^T has eigenvalues 1/2,1/6 on those sectors for normalized C. The K operator is skew with respect to the inverse-readout Gram metric, not necessarily the ordinary edge metric.
- Polar inversion on faces and signed inversion on edges satisfy C P=-A0 C, not C P=A0 C. Keep the convention explicit.

## C4. Verification boundaries
- Hidden kernel is invariant under both phase increments and J; it is not exposed by either residual readout. Paired hinge readouts expose all eight; paired flux readouts expose all eight after one A or B interval.
- The collective response is a chosen equal-weight diagnostic, not a derivation of the complete scale-dependent frustration law.
- Native group action, phase ordering, orientation reversal, and Clifford grade/parity are distinct operations. Do not identify them without a verified intertwiner.

## C5. Hidden chart symmetry
Reference: IAM_dual_carrier_clifford_ledger_verify.py.
- The exact stabilizer of the hidden eight under native quaternion conjugation has order 20: the normalizer of the selected H5 subgroup (Dic5).
- Six conjugate hidden charts therefore occur, indexed by the six unoriented native H5 axes. These charts are not assumed to be six independent stores.
- All 15 pairs have rank 16 when concatenated (certified by a nonzero modular minor; rank cap 16). Every pair intersects only at zero.
- Their joint span has rank at least 32 by the modular test. Each chart lies in the 32-dimensional planar kernel of the instantaneous C readout, since C is conjugation-covariant. Hence the full span is exactly that kernel.
- The local Cl(2,0) pair is preserved under conjugation and applies to every chart; the full Cl(3,0) basis of the original H24 residual has not been shown to restrict to a hidden chart.

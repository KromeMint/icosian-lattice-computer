# IAM Orthogonal Lag Build v4 — mixed-plate development

10 December 2026. Standalone research prototype; prior build unmodified. Run `python native_lag_v4.py` with Python 3, standard library only. `results_v4.txt` is the actual execution log. The v3 files and historical clock CSV are retained as dependencies and provenance.

## Mixed plate construction

Use v3's search-selected first orthogonal leg r = a^-1 w, with w the signed overlap selector. The source and Galois-conjugate leg are combined on every tick: H' = H r sigma(r). This is a proposed mixed-plate update, not a previously verified hardware interconnect. The shadow here is specifically the golden conjugate plate; a separate orthogonal shadow plate is not implemented. All group factors are exact golden pairs with a common power-of-two denominator. Reduction of common factors of two is representation canonicalization, not geometric normalization. The mixed accumulators are not assumed to lie in the finite 2I group.

For each lane the 30-tick factor stream is periodic and its ordered product M has unit norm. Put t = 2 Re(M). The computed reduced dyadic denominator depths d of t are 24, 24, 25, 19, respectively. Other tested factor streams q sigma(q), r sigma(q), q sigma(r) are also recorded in the execution log. No claim of optimality is made for the selected streams.

### Proof of nonperiodicity and exact lag readout

In R = Z[phi], reduction modulo 2 gives F4 because X^2-X-1 is irreducible modulo 2. Thus divisibility by 2 defines an additive valuation on the dyadic localization R[1/2]. Let t_k = 2 Re(M^k). Unit norm implies M^2 - t M + 1 = 0, so t_0 = 2, t_1 = t, t_(k+1) = t t_k - t_(k-1). If v_2(t) = -d < 0, induction gives v_2(t_k) = -kd for k >= 1, since the two terms have unequal valuation. Thus M cannot have finite order. This is a statement about exact arithmetic, not finite storage.

Given two registered snapshots (x,H) and (y,G) of the same advancing accumulator, find the residual phase r in 0..29 by advancing x to y. Let F be the r-factor ordered prefix starting at x, and M the full cycle product starting at x. Then H^-1 G F^-1 = M^k, where elapsed ticks = 30k+r. If the reduced trace denominator has depth v, k = v/d; the zero case is accepted only if the relative quaternion equals identity. The executable additionally verifies the full reconstructed quaternion, rejecting inconsistent snapshots even when trace depth alone matches. It needs the registered seed, source phase, reference selector and two snapshots, not a stored timeline. Backwards time is not supported by this decoder. Signed data and direction matter. No claim of fault tolerance beyond the tested wrong-sign controls.

## Radial option and negative controls

The September causal-memory concept describes m phi^s and inter-scale conjugate-plus-phi^2. For J(x)=phi^2 sigma(x), J^2=1, J sigma(x)=phi^2 x, sigma J(x)=phi^-2 x. J alone provides no growing temporal depth. The two reflections compose to a radial translation. For a nonzero conserved mantissa, (m,s)->(m,s+n) is a compact exact representation and n is a difference of shell coordinates. This is useful only if the scale is retained and the same mantissa is compared, not arbitrary changing computational payloads. It is an explicit evolving coordinate, and noncanonical representations m phi^s = (phi m) phi^(s-1) can alias. Zero loses all radial information as a value (though separately stored scale metadata could still distinguish it). Scalar conjugate products retain only sign parity: N(phi^n)=(-1)^n. Fixed-width modulo 2^w test starting from (1,0) has period 3*2^(w-1), verified for w=1..12. The compact radial option has not been substituted for the mixed accumulator in the four-lane tests.

## Tests and limitations

- 256 compact radial checks, 215 materialized radial/conjugate checks, modular return and zero/reset/noncanonical controls.
- 960 mixed age checks across every start phase on all four lanes; exact mixed cycle depths measured, 7200-tick powers checked. At 7200 ticks max numerator limb sizes 5761, 5761, 6001, 4561 bits, respectively.
- 576 mixed-registered raw quaternion transfers, 384 recurrence lane checks, 576 deliberate sign-error controls, 364 direct sequential versus jump comparisons. Max sampled delay 9856 ticks. Input limb widths 16/127/521/2048; includes initially zero payload. The integration reinitializes the test clock snapshots for individual messages and uses host generation barriers; it is not a continuously advancing asynchronous hardware simulation. The first integration run encountered a Python local-variable shadowing error, corrected before the recorded successful run.
- The mixed accumulator is an additional evolving state, not a free view of arbitrary payload. It grows in bit width; snapshots must be transmitted or observed, exact integer operations must be implemented. The prototype uses host integers, static geometry tables and reference scheduling. No RTL or hardware measurements, no unlimited memory, no cryptographic capability claims.
- The historical 1080-label scheduler is distinct and not replaced here. Next target: state compression under a specified lag window with explicit alias/overflow guards; continuously advancing event-driven integration; physical mixed-plate routing and RTL.

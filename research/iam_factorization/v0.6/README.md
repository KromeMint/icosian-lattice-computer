# IAM factorization v0.6: exact paired cofactor projection and non-smooth stress corpus

Checkpoint following v0.5 weighted ratio atlas. This is an exact software experiment, not a new complexity bound, a result about P versus NP, or a measurement of quantum/native clock speed.

## 1. Stress inputs and isolation

The six inputs in `rough_inputs.json` were generated from fixed seed 2026120706. Two inputs each at 40, 48 and 52-bit equal-width prime factors. For every factor f, f=12t-1=2r+1, with f,r,t prime. Thus f-1=2r, f+1=12t. Both neighbours have a prime cofactor much larger than B=100000. Difference factorizations of the original six are recorded for context; they were not selection criteria. In the seventh independent input, the seed is 2026120748, both factors are 48 bits, q/p>=8/5, q-p=24g with g prime. The seven inputs were not chosen based on solver success.

`rough_inputs.py` and `rough_gap.py` use SymPy for generation only. Certificates for all 43 primes (six per initial input, seven for additional input) are recursive Lucas certificates. For n>2, a certificate gives a complete certified prime factorization n-1=product(l^e) and a witness a such that a^(n-1)=1 mod n and gcd(a^((n-1)/l)-1,n)=1 for every distinct l. For any prime divisor d of n, the order of a modulo d divides n-1 but cannot divide (n-1)/l for any l, so equals n-1. Therefore n-1 divides d-1 and d>=n, proving primality. Recursion ends at 2. Verification needs only the Python standard library.

The blind modes read only `blind_inputs.json` or `rough_gap_blind.json` containing N,k,trial, never the factor certificates. The promise mode additionally knows *both factors* have the above prime-neighbour form, but receives no factor values. The prime-gap property is not supplied even to promise mode.

## 2. Exact paired projection theorem

Let p,q positive odd integers, pq=N, gcd(m,n)=1, scale s=2 if both weights odd and s=1 otherwise. Define x=(mp+nq)/s and y=(mp-nq)/s, and C=4mnN/s^2. These are integers, and x^2-y^2=C.

For M>=1, set H=sM. The projected set
P_M={ (mP+nQ)/s mod M : 0<=P,Q<H, PQ=N mod H, s divides mP+nQ, and P,Q odd when H even }.
All true weighted means satisfy x mod M in P_M.

Proof: reduce actual p,q modulo H, writing p=P+Ha and q=Q+Hb. Then x=(mP+nQ)/s+M(ma+nb), as required. Their residues obey the other defining constraints. Moreover, using Y=(mP-nQ)/s gives X^2-Y^2=4mnPQ/s^2=C mod M (4mnH/s^2=4mnM/s is integral), so P_M is a subset of the square-only projection. The division uses the lifted modulus, not an inverse of 2 in an even ring.

Enumeration is exact: fixing P, let g=gcd(P,H). PQ=N mod H has no solution unless g divides N; if it does, Q lies in the single class Q=(N/g)(P/g)^(-1) mod H/g (all Q when H/g=1). This gives the entire fibre without scanning all pairs. Parity and the weighted projection are then applied.

For odd prime l with l not dividing N, if l does not divide mn, the projected set equals the square-only set: the quadratic mP^2-sxP+nN=0 has a root iff its discriminant s^2(x^2-C) is a square, and a root is nonzero because nN is nonzero. Q=N/P completes the pair. When l divides one weight, the other is a unit (coprimality), so x is a unit. Conversely every nonzero x can be achieved by choosing the associated cofactor and solving for the other. Hence P_l=F_l^*, strictly stronger than the square mask (which allows every x in this case). This identifies both the improvement and its limitation.

Native phase lanes retain their original period divisible by 120. Intersect the lanes with P_120 to preserve the four H30 clock address, and supply P_l for each extra prime to the exact quotient-coordinate scanner. CRT folding, finite differences D(x+h)=D(x)+h(2x+h), square testing and final factor certificates are unchanged. A zero mask certifies a cell has no admissible weighted mean. A nonempty local mask does not certify an integer factor. The classical modular hyperbola and its projections are prior art, see Hittmeir, *Integer factorization as subset-sum problem*, https://arxiv.org/abs/2205.10074. The checkpoint is the integration into the native software representation, not an assertion of novelty of modular hyperbolas.

## 3. Conditional prime-neighbour promise

For f=12t-1=2r+1 with f,r,t prime, f=3 mod 4 and f=2 mod 3. For prime l>=5 below f/12 (guarded by the supplied width), f, r and t exceed l. Therefore f cannot be 0, 1, or -1 mod l, respectively by primality of f,r,t. These additional restrictions are applied separately to P and Q at each modulus whose factors include l, before projecting. Proof of no false rejection is the same reduction of p,q modulo H, now with the congruence restrictions necessary for this promised input class. This is a *conditional* solver, not an unrestricted sieve; do not use this promise on arbitrary semiprimes. Final factors are always checked by multiplication.

## 4. Runs, budget and controls

- Original six: Q={40:15,48:31,52:63}, e=64, 24 primes 7..103, 4 folds, fold_min=100000, base_index=1024, no identity stream, index cap 2^35, total span cap 2^44, square-check cap 500000. Same settings for v0.5, v0.6 blind and conditional modes.
- Independent 96-bit prime-gap case: same settings at Q=31.
- Pollard-Brent rho: 40 million modular evaluations per input, batch size 128. Stage-one p-1 with bases 2,3,5,7,11 and Lucas p+1 with parameters 3,5,7,11, B=100000. Exponent is lcm(1,...,B). No stage-two, ECM, QS or NFS comparison.
- The raw logs preserve all windows, caps and unknown outcomes. Timing is recorded but runs overlapped; use indexed search positions and square checks for matched algorithmic work. These metrics are not the same as rho modular evaluations and do not capture all setup/CPU work.

Initial six results: v0.5 5/6, 33426 checks, 83527036962 indexed positions. Blind v0.6 5/6, 26609 checks, 64146953036 indexed positions. Conditional v0.6 6/6, 1632 checks, 6369811859 indices. Rho 5/6, but a different failed input. All 12 smoothness controls returned no factor at stage one. Both blind atlas versions hit UNKNOWN_INDEX_BUDGET for 13800305700235776994878964548601; this is not a falsification or proof of no solution. The conditional method recovered it. An independent recovery run changes Q and fold settings using only public input; keep its result separate.

Prime-gap case: N=32718766809347724463272969841=142722677227667*229247148700523. Gap=24*3605186311369. v0.5 3597 checks, 10591564956 indexed; blind v0.6 2610 checks, 7832904625 indexed; conditional 74 checks, 506577457 indexed. All three recover exact factors, rho recovers them, both smoothness controls return no factor.

## 5. Verification and reproducibility

Initial test harness prime-field loop accidentally tried even N despite the representation's odd-N hypothesis; corrected by using the odd representative of N modulo l. The original assertion error was a test-domain error, not a failed valid factor certificate. Re-run checks passed: 504 explicit modular projections, 340 field equivalences, 420 exhaustive complete factor-set comparisons (963 cell scans), 30 true-cell tests, 43 independent prime certificates. `verify_results.py` checks every reported recovered pair and retains unknown outcomes. See recorded text.

Run from this directory (Python 3.10+; SymPy needed only to regenerate input data):

    python rough_inputs.py
    python rough_gap.py --check
    python verify_projection.py
    python run_blind.py atlas
    python run_blind.py paired
    python run_blind.py promise
    python run_blind.py brent
    python smooth_controls.py
    python rough_gap.py atlas
    python rough_gap.py paired
    python rough_gap.py promise
    python rough_gap.py brent
    python recover_rough.py
    python verify_results.py

Full raw logs are distributed in compressed archives adjacent to this README; source and compact CSV are available independently. Do not mistake a budget exhaustion for an arithmetic failure or convert a successful conditional test into a blind result.

### Separate blind recovery outcome

The N-only planning score (estimated projected index count + 100000 per active cell) selected Q=127 from 63,95,127. Five folds, fold_min=50000, unchanged index cap 2^35, still UNKNOWN_INDEX_BUDGET: 14530 checks, 34359734772 indexed positions, 93.74 seconds (not a controlled timing). This is preserved, not excluded or averaged into successful runs. In total 25 successful benchmark factor results and 4 unknown outcomes (three matched runs and one separate recovery), along with 14 stage-one no-factor outcomes.

The hard input is not an unknown factorization: the promise-aware and independent Brent runs return the exact certified p,q. The unresolved question is whether this blind atlas strategy finds it inside the chosen finite budget. This checkpoint makes no unrestricted performance guarantee.

The standalone source ZIP excludes the large raw logs. Download the adjacent `logs/` XZ files and run `python restore_logs.py logs` from the source directory to reconstruct them exactly; both compressed and decompressed SHA-256 hashes are checked against `log_manifest.json`. The compact CSV and text verification reports are already included.

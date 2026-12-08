# IAM v0.9 — Golden Prime-Family Closure

**New starting point (v0.9.0).** This is a separate implementation and research baseline. The complete previous builds v0.1–v0.8 remain their own provenance records; none of their source, logs, or results is replaced. Frozen v0.8 head: [69355633350ecce6edd82dd16024a5451902e719](https://github.com/KromeMint/icosian-lattice-computer/commit/69355633350ecce6edd82dd16024a5451902e719).

Mathematical source: [Prime Framework — Native Golden Prime Walks and Prime Families](https://github.com/KromeMint/Math/blob/b4710bf2ab66a8a3ba959bc3f501c06914211dbc/PRIME_WALKS_AND_GOLDEN_CLOSURE.md). See PROOFS.md for the new first-nonunit completeness and signed scalar phase theorems.

## New architecture

- `golden.py`: exact integer scalar pair, norm, conjugate, forward/inverse shift, signed overlap, arbitrary jumps, projective rank recovery and prime family signature.
- `polyfold.py`: product/remainder trees over the composite residue ring (monic divisors, no field assumption). Kronecker packing uses exact no-carry slots.
- `packed_backend.py`: portable Python integer multiplication, optional Linux libgmp acceleration of the identical exact packed product; no factor oracle.
- `engine.py`: folded first-nonunit closure, direct partial factor witnesses, common-family divisor fallback, mathematically distinct outcomes and explicit coverage.
- `carrier.py`: byte-identical inherited 600-cell carrier from v0.8. Four H30 clocks provide a logical row-address layout (lap, clock, tick), each lap covering all 120 vertices; the arithmetic is still a CPU prototype, not a physical 600-cell hardware routing or timing result.
- `run.py`: standalone CLI; depends only on Python standard library unless optional GMP is selected. It never loads witnesses or imports a primality/factorization oracle.
- `verify.py`: independent exhaustive and bounded regressions, same-family controls, signed return checks, scalar identities, the inherited four clocks, and exact polynomial/backend cross-checks.
- `verify_prime_math.py`: previously published 1,136,821-address and 99,999-integer mathematics census.
- `generate_manifest.py`, `blind_inputs.json`, `run_benchmark.py`, `audit_benchmark.py`: preregistration, blind execution, witness reveal and audit. SymPy is used only for generating/auditing the random benchmark oracle.

## Run

```bash
python verify.py
python verify_prime_math.py
python run.py 4181
python run.py 1223 --profile
python run.py 8845341537508190401 --max-width 65536 --backend gmp
```

Result status is one of FACTOR (proper factor/cofactor), PRIME (proved by full gap coverage or certified common-family restriction), UNKNOWN_GAP_BUDGET, UNKNOWN_FAMILY_BUDGET. A factor need not be prime for an arbitrary composite; the solver returns a verified proper split. For a prime, optional profile recovery has a separate rank search budget and may report UNKNOWN_RANK_BUDGET. No factorization of N±1 is supplied to the engine.

## Boundaries

For complete coverage the gap bound is floor(sqrt(N))+1. The width is near its square root, i.e. O(N^(1/4)) stored directions, with polynomial tree arithmetic costs and additional family fallback costs. This is exponential in input bit length and is related to classical order-recovery and product-tree techniques. No asymptotic superiority, P=NP result, quantum/RSA-scale breakthrough or hardware speedup is established. The 111-bit prior trial is included only as a known bounded regression with a substantially smaller search width; its old result stays intact.

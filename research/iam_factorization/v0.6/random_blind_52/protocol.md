# Random blind 52-bit factor tests, preregistered

Two independent product samples with distinct 52-bit factors; each factor sampled by rejection from uniform odd 52-bit integers, using a Random generator seeded once by 256 OS-entropy bits. No ratio, closeness, p±1, prime-gap, smoothness, carrier or solver-success selection. Primality recursively certified. Before search, publish N,k and SHA-256 commitment to the witness/seed file; reveal witnesses after search. The blind worker reads only N,k,trial. Factor width k=52 remains the prior common to earlier tests.

Unchanged v0.6 paired-cofactor projection algorithm (promise=False), Q=63, e=64, primes P24, four folds, fold_min=100000, base_index=1024, identity=False, index cap 2^36 (twice v0.6 matched cap), max_total_span=2^44, max_windows=100000, square check cap 500000. No adaptive choice or reselection after seeing outcomes. Record full status, exact factor(s), work counters, timings, trace and every window. Log progress at each wave only; this does not change the search. Report budget exhaustion as unknown, never as no factor. Independent Brent at 80M modular evaluations, p±1 stage-one at B=100000. Record p±1 and gap smoothness only after input selection; do not discard any input.

No new factoring algorithm or construction promise in this test.

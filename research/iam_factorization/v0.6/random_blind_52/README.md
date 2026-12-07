# Results: unrestricted random 104-bit semiprimes

The protocol, both public inputs and the SHA-256 commitment to the seed and certified factor witnesses were committed **before** either search at 1896874501264a9297a53caebd01b1d58f05996e. No reselection. The preregistered solver was the existing v0.6 blind paired projection with a doubled cap (2^36). No mathematical modification: the runner adds only a progress print per wave. Both were independently recovered below even the old 2^35 indexed-position cap. Timings are elapsed wall time, with overlapping runs, not controlled single-core benchmarks.

| trial | N (104-bit) | p (52-bit) | q (52-bit) | paired status | checks | indexed positions | seconds |
|---|---|---|---|---|---:|---:|---:|
| 0 | 14784751702857197468767714000613 | 3602489581242649 | 4104037324587437 | FOUND | 17135 | 33761376257 | 48.287 |
| 1 | 12944290656983772078636016432277 | 3041572966939937 | 4255788303512821 | FOUND | 13229 | 29688435302 | 45.881 |

Brent at 80M evaluations: 0 FOUND at 33401854, 1 UNKNOWN_BUDGET. p-1 and Lucas p+1 stage one at B=100000: no factor on 0; both FIND a factor on 1. The latter is not a hard smoothness control. Do not discard it or claim both random inputs are two-sided non-smooth.

Post-selection largest prime factors:

| trial | p-1 | p+1 | q-1 | q+1 | q-p |
|---|---:|---:|---:|---:|---:|
| 0 | 446911 | 769319 | 50496191 | 6896089 | 10300413689 |
| 1 | 30341 | 1442327 | 23643268352849 | 51148507 | 303553834143221 |

Thus sample 0 is non-smooth on both ±1 sides of both factors as well as on their gap at B=100000, without having been screened for it. Sample 1 has a smooth p-1 and was retained. The largest prime factor of each listed integer is certified, as are the four original factors. Both paired searches receive only N,k,trial and promise=False. The seed replay, witness hash, certs, exact factor products and neighbour decompositions were independently checked.

Reproduction: run python run_random.py 0 paired and python run_random.py 1 paired, analogous brent, p-1, p+1 modes. audit_results.py uses SymPy for seed replay and neighbour factorization; the witness certificate verifier uses the Python standard library. The full window progress is preserved in lossless XZ files with SHA-256 hashes in log_manifest.json. Decompress them to the original JSON filenames using restore_logs.py from this folder before running audit. All source dependencies are in the parent v0.6 directory. No new exponent, P=NP, or hardware speedup claim.

### Winning native-address cells

| trial | weights m:n | scale s | x | signed y | software address (clock, phase) |
|---|---|---:|---:|---:|---|
| 0 | 41:36 | 1 | 295447416516096341 | -43270854199123 | (3,11) |
| 1 | 7:5 | 2 | 21284976143071832 | 6034625507727 | (1,2) |

Both exactly satisfy x^2-y^2=4mnN/s^2, and inverse recovery returns certified p,q. Address = divmod(x mod 120,30); it is a software label, not a physical timing measurement.

# v0.9.17 — mixed orthogonal branches on arbitrary node chords

Parent: 90fa805d17d5b652d8578ca3e54e7885550bb654 (v0.9.16).
Correction to the previous orthogonal geometry: the compared endpoints
need NOT be orthogonal or conjugate. An orthogonal is an auxiliary branch
of the *chord*, not a required relationship between the two endpoints.

## Geometry and exact phase sources

For a unit origin q and target r, exclude only coincidence, antipodes
and orthogonality of q,r (those already had separate studies). No
conjugacy relation is required. There are 88 targets per origin.
Choose u orthogonal to q; independently choose v orthogonal to r.
There are 30 choices for each orthogonal branch. For any unit p,
right translation of all nodes leaves exact raw chord products invariant:
((a-b)p)*conj((c-d)p)=(a-b)*conj(c-d).
This applies before any Galois sewing or projection to a scalar trace.
Consequently normalize q=ONE without throwing away a raw word.
The first source audit verifies all 120 right translations of each
of the 184 retained literal source motifs.

Triangle: d=r-q, e=u-q, f=r-u. Raw words d*conj(e),
d*conj(f), e*conj(f). 2640 normalized motifs, 316800 across the carrier.
Double branch: d=r-q, e=u-q, h=v-r, k=v-u. Raw words
d*conj(e), d*conj(h), d*conj(k), e*conj(h),
(v-q)*conj(r-u). 78480 normalized motifs after excluding u=v
(the triangle already covers that subcase), 9417600 across the carrier.
Pair ordered words only within the same triangle or double motif.
Retain actual vertex indices and sewing in every source record.

First pass uses the six native sewings with existing rational trace
projection and deduplication. Second adds the direct trace pairs of
the *unsewn* raw words, rational and golden mixed alike. Direct pairs
do not require conjugacy between the traces. Deduplication allows
axis swap and even-lift sign changes, and simultaneous (not independent)
golden conjugation of both axes. Excludes all previously tested
rational pairs and already covered direct conjugate rectangles.

| Geometry | New rational pairs | New direct golden/mixed pairs |
|---|---:|---:|
| triangle sewn | 9 | 0 |
| double sewn | 159 | 0 |
| raw direct pair | 19 | 232 |
| total | 187 | 232 |

No additional individual trace classes from the sewn source catalogue.
The 419 new phase pairs are not 419 independent orders.

## Exact phase relationships

Eleven pairs exhibit T_m(t)=+-T_n(u) for m,n<=12, using exact
Q(phi) arithmetic and the determinant-one trace recurrence.
Nine are phase-doubling identities. Two are distinct raw pairs
that collapse after the existing lift E:
- t=-4/3, u=-2/3+4phi/3; T_2(t)=-T_2(u)=-2/9.
  Since E is divisible by 4, T_E(t)=T_E(u).
- t=1/2, u=-1+3phi/2; T_3(t)=T_3(u)=-11/8.
  Since E is divisible by 3, T_E(t)=T_E(u).

These are exact global dependencies, not factor witnesses. Each of the
nine doubling pairs produced exactly 512 full-modulus aliases on each
of the six residuals, all refined without a proper factor. The two
other pairs had identical lifted traces, as predicted.

## Matched residual tests

Same 18906-bit E from v0.9.15 and same L=1024 fold width. No exponent
or proof-cap adjustment, no external factoring oracle. All six remaining
dependencies as in v0.9.16 completed all three passes without a new factor.
All 417 nonidentical pair rectangles per residual completed; 2 raw pairs
per residual identically lifted. Across six, 2,623,537,152 logical
coordinates covered (not individually scalar executed operations).
Exact relation predictions confirmed in the ledger audits. No proper
factor witnesses. Prior 37-bit factor, 59-bit parent closure, and
fresh-prime proof results 6/6 (128), 6/6 (192), 3/6 (256) unchanged.

| Residual bits | Triangle s | Double s | Raw direct s |
|---:|---:|---:|---:|
| 181 | 1.543 | 18.669 | 95.700 |
| 200 | 1.353 | 21.145 | 100.997 |
| 219 | 1.721 | 22.419 | 110.334 |
| 243 | 2.146 | 25.170 | 121.282 |
| 247 | 2.140 | 25.370 | 118.987 |
| 253 | 2.171 | 24.285 | 116.209 |

Parallel wall 2.206 s, 25.422 s, 121.334 s respectively.
Construction 5.890 s, 60.706 s, 11.273 s respectively.
Host software timings, no hardware throughput claim.

## Reproduce

Inside this directory with the sibling sources checked out; decompress
archived JSON in this directory and the v0.9.15 and v0.9.16 directories.
```sh
sha256sum -c SHA256SUMS
for dir in . ../v0.9.15-holonomy-atlas ../v0.9.16-orthogonal-atlas; do
  (cd "$dir"; for f in *.json.gz; do gzip -dc "$f" > "${f%.gz}"; done)
done
export PYTHONPATH=../v0.9.12-sewn:../v0.9.15-holonomy-atlas
python verify_mixed.py
python phase_relations.py
python audit_mixed_results.py
# Optional full replay
python mixed_atlas.py triangle
python mixed_atlas.py double
python raw_pair_atlas.py
python mixed_test.py triangle
python mixed_test.py double
python raw_pair_test.py
python audit_mixed_results.py
```

The exact sources and complete prefix/coverage ledgers are preserved.
This is finite mixed-source testing of unit vertices and their chord
words, not exhaustion of all possible nonunit node values or longer
mixed holonomies; no asymptotic recovery claim.

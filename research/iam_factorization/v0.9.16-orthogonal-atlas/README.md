# v0.9.16 — native orthogonal holonomies

Parent: v0.9.15-holonomy-atlas, 38b2bf9004d589b0bcef32bb53b81154261807b7.
Only phase sources added; the existing shared exponent (18906 bits),
L=1024 fold axes, exact folded search, and prime proof remain unchanged.
No new lift or arbitrary independent trace cross-products. All source
construction is independent of the input moduli.

## Geometry

With the exact golden quaternion coordinates, dot4(q,r)=0 identifies
30 orthogonal vertices for each of 120 vertices. For each oriented
connection h=conj(q)*r is a pure unit quaternion, h^2=-1. Right
multiplication by h traverses q,r,-q,-r,q. There are 3600 directed
orthogonal edges, 1800 undirected edges, 900 oriented four-cycles
(up to cyclic rotations), and 450 unoriented four-cycles. Verified
independently; the initial atlas log's "orthogonal_H4_cycles" count
of 900 refers to oriented cycles.

Let q,r be orthogonal nodes and a,b their respective transported
endpoints. Require dot4(a,b)=0. Generate actual incoming/outgoing
chord comparisons, diagonal comparison, orthogonal-rail and clock-rail
comparisons. Apply the six native conjugate sewings and pair only phases
derived from the same exact source diamond. Preserve direct golden
traces and verify their sewn conjugates. Deduplicate by exact trace
sign (E is even), and golden sign/conjugacy; retain first source
representative and exclude channels already tested by v0.9.15.

| Transport | Native motifs | New rational | New paired | New golden |
|---|---:|---:|---:|---:|
| H4 cycles + synchronous H30 steps 1..5 | 3600 + 18000 | 5 | 233 | 15 |
| Separate H5-left, H6-right | 14400 + 18000 | 0 | 0 | 0 |
| Relative signed H30 steps 1..5 in either direction, distinct | 87000 | 2 | 84 | 1 |

The last row keeps only diamonds with orthogonality at both endpoints.
Added 7 rational traces, 317 rational source pairs, 16 golden rails.
Combined with the prior shared atlas: 97 rational traces, 568 rational
pairs, 45 golden rails (counts are trace classes, not independent orders).

## Matched tests

Six outstanding dependencies: five original unresolved composite residuals
and the 200-bit cofactor of the sixth after the independently verified
37-bit split from v0.9.15. All six fully completed both new-channel
passes without a proper factor. The unchanged prior atlas was replayed
in full on the reduced cofactor as a separately recorded control:
UNKNOWN (49.304 s). No factor recovery is claimed. The previous
256-bit parent proof's closure remains 59 bits. Fresh prime results remain
6/6 at 128, 6/6 at 192, 3/6 at 256.

| Residual bits | First pass (s) | Relative pass (s) |
|---:|---:|---:|
|181|39.188|9.684|
|200|41.109|9.875|
|219|45.048|11.541|
|243|51.566|12.562|
|247|50.082|12.282|
|253|49.183|12.499|

Parallel wall: 51.618 s and 12.601 s respectively. Atlas construction
9.648 s, 11.248 s, 30.202 s respectively; host software timings only.
All 317 new paired rational rectangles and 14 nonredundant conjugate
rectangles completed for each residual. Two conjugate channels had
identical lifted traces. Logical rectangle coverage: 2,082,471,936
coordinates across both passes and all six inputs (not scalar
operation count). Complete channel ledgers are archived.

Four native phase pairs have the *exact* relation T_2(t)=t^2-2:
(1/4,-31/16), (-7/4,17/16), (-3/4,-23/16), (-6/5,-14/25).
Each yields 512 full-modulus aliases on each residual, consistent
with the identity T_(2jE)(t)=T_(jE)(T_2(t)) for j=1..512.
All such rows were refined; no proper gcd. All other paired
channels had no nonunit rows. These repeated exact aliases are
geometric phase doubling, not independent discoveries or factors.

## Reproduction

Run inside this directory in a clone including the sibling research
directories from the parent commit. Decompress archives in this
directory and the parent v0.9.15-holonomy-atlas directory:
```sh
sha256sum -c SHA256SUMS
for f in *.json.gz; do gzip -dc "$f" > "${f%.gz}"; done
(cd ../v0.9.15-holonomy-atlas; for f in *.json.gz; do gzip -dc "$f" > "${f%.gz}"; done)
export PYTHONPATH=../v0.9.12-sewn:../v0.9.15-holonomy-atlas
python verify_orthogonals.py
python verify_orthogonals.py relative
python audit_results.py
# Full regeneration:
python orthogonal_atlas.py
python orthogonal_fibers.py
python orthogonal_relative.py
python orthogonal_test.py
python orthogonal_test.py relative
python cofactor_control.py
python audit_results.py
```

The source audit reconstructs each retained quaternion trace and pair,
checks every golden conjugate sewing, and independently counts the
orthogonal four-cycles. The negative finite test does not establish a
universal limit. More general orthogonal words, alternate lifts or
asynchronous mixed H5/H6 transports are not claimed exhausted.

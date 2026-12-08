# IAM v0.9.1 — Native ordered golden fold (research extension)

Parent: frozen [v0.9.0 checkpoint](https://github.com/KromeMint/icosian-lattice-computer/tree/0be3e4fae958da57e3964d5240f1358cb57a77df/research/iam_factorization/v0.9). No older build or its outcomes are changed.

Aaron's correction: use the existing reversible native golden transform, retaining vertex order and information; do not substitute a generic streamed tree. The December 1 shadow-chord work gave the ordered pair transform u=p+phi^-1 q, w=phi^-1 p+q and inverse p=phi u-w, q=phi w-u. The exact historical note path was not recovered from the prior conversation index, but the transform is rederived and independently checked on the inherited exact 600-cell here. The committed native antipodal ROM remains a separate involution. This extension uses the unit/determinant preservation and golden exponent transport to derive a new ordered product recurrence and native triangular-string multipoint evaluation. It does not assert that the historical shadow-chord map itself was already a factoring algorithm.

- golden_fold.py: pair transform, exact golden ring operations, reusable ordered child, packed ternary coefficient slots, triangular exponent sequence, first nonunit detection. No separately constructed product/remainder trees.
- engine.py / run.py: v0.9 first-nonunit and certified common-family outcomes, unchanged logical four-clock address convention and explicit budgets.
- carrier.py, golden.py, packed_backend.py: byte-identical copies of v0.9.
- verify_fold.py / verify_engine.py: direct exact geometry, recurrence, polynomial and classification tests.
- replay.py: known input comparison; no witness reads. Pass --full-public-bound to replace the prior capped gap bound by floor(sqrt(N))+1. Original capped results remain unchanged.
- PROOFS.md: mathematics and limitations.
- RESULTS.md: raw evidence and measured same-bound comparisons.

Example: run python verify_fold.py, python verify_engine.py, python run.py 4181. To reproduce the 79-bit recovery, run python replay.py rough_40x40 --full-public-bound from this directory. Default backend is portable Python in the solver; optional Linux libgmp only accelerates exact packed integer multiplication.

This is a separate verified CPU research extension, not an RTL implementation or a new blind benchmark. It uses O(s+r) ring coefficient storage rather than expanded product/remainder trees, where s is the fold width and r the number of opposing rows, but bit lengths, packing buffers and GMP temporaries are real costs. No sub-exponential factoring, universal constant-space compression, or general hardware speed claim follows.

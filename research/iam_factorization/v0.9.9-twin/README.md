# v0.9.9-twin — multiple quaternion carrier chord query

Exact native clock-derived twin words, 34 projective trace classes,
20 paired query groups. 26 non-rational golden traces. Four-coordinate
golden quadratic fold and independent trace-order audit.
Preregistration: 3465aed6a304907f4bbe717f5778f4f3a071892e.
Previous versions unchanged. The cross-phase reference is a separately
labeled post-run experiment on the same inputs.

```sh
python twin_geometry.py
python verify_twin.py
python run.py 142324516782247 --lift-width 256 --fold-width 64 --max-gaps 4096
python benchmark_twin.py all  # fresh copy without result files
python audit_twin.py          # released witnesses required
python verify_cross.py
python cross_replay.py
python audit_cross.py
```

SymPy is used by tests, generator and independent rank audit, not solver.
GMP is optional packed convolution backend. All 16 audit_small_XX.json
shards concatenate as arrays to reconstruct the generated audit_small.json.
Wide order bounds may be incomplete; exact folds still provide prefix
certificates. See RESULTS.md and PROOFS.md. Neither a new asymptotic
factoring theorem nor a practical large-key attack is claimed.

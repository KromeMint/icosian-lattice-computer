# IAM v0.9.6 — native Gram-plane rotor factor experiment

Separate successor to the frozen golden scalar/envelope build.
Enumerates actual ordered 600-cell and H24 triangles, uses the
rational Gram-plane overlap to generate five exact quadratic
rotors, then lifts and folds those plane sequences. See PROOFS.md,
geometry_atlas.json, and geometry_census.json.

```sh
python verify_planes.py
python geometry_audit.py
python run.py N --lift-width 2097152 --fold-width 524288 --max-gaps 274877906944
python benchmark.py
```

Independent lift and fold widths. A maximum gap cap is per plane.
All seed probes precede folded scans; arms are ordered from the
geometry catalogue, not target factor data. Proper gcds are
verified by division; full aliases and budget stops remain
explicitly unresolved. This is not a primality classifier.
External SymPy is used only by the generator and post-run audit.

## Reproduction and audit

See RESULTS.md for the matched wide scalar comparison and preregistered 100-input sweep.
Run the frozen v0.9.5 baseline in a sibling v0.9.5 directory (or the local
iam-factorization-v0_9_5 directory). scalar_control.py was run with the latter
path; adapt its single path if using the repository layout.

```sh
python audit_benchmark.py
python sweep_run.py
python sweep_audit.py
```

Do not run the random generator again when reproducing the committed census:
public inputs and revealed witnesses are retained, and the audit regenerates
the same samples from the revealed seed.

# IAM v0.9.7 — cyclic geometric query engine

Frozen successor to v0.9.6; distinct preserved software checkpoint.
Recursive envelope updates, native class compression, exact transported
prefixes, safe full-alias stripping and deterministic query scheduling.
Eight query states (golden plus seven plane states), representing ten
native nonfinite classes and golden. No target-dependent selection.

```sh
python verify_scheduler.py
python run.py 142324516782247 --lift-width 256 --fold-width 64 --max-gaps 4096
python run.py 142324516782247 --mode terminal --policy all
python run.py 142324516782247 --mode terminal --policy scalar --max-gaps 32768
```

The public CLI default is the experimental cycle schedule; terminal
mode is the recommended comparison because it avoids repeated folds.
Both modes recursively lift all live states and probe their coefficients;
the difference is when costly folds occur. Status UNKNOWN is not a
primality assertion. Python bigint fallback or optional GMP backend.
See PROOFS.md and RESULTS.md. Audit utilities require SymPy; solver does not.

Reproduction: public inputs.json was committed ahead of execution. Revealed
witnesses.json enables regeneration and independent rank diagnostics.
Run benchmark.py small / wide in a fresh copy without saved output files.
Then python audit.py. Do not regenerate a new seed for reproduction.

Post-run on-demand optimization (same input replay, not a fresh trial):
```sh
python terminal_lazy.py 188698932268577943047676660021877761943 --lift-width 524288 --fold-width 131072 --max-gaps 17179869184
python verify_stream.py
python lazy_replay.py
python optimized_scalar_replay.py
```
The on-demand stream variant is the recommended next research baseline;
the matched streaming scalar comparison was slightly faster on the
single wide replay. See RESULTS.md.

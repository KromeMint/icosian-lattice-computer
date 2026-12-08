# IAM factorization v0.9.2 — ordered coefficient recurrence and tiled golden evaluation

Experimental successor; v0.9.1 and previous versions remain unchanged.
See PROOFS.md for the coefficient recurrence and exact index transport.
No floating-point operations, factor oracle, rank witness, p±1
factorization, or physical RTL is used by the solver.

```sh
python verify_window.py
python verify_engine.py
python run.py 4181 --backend gmp --max-width 4 --max-gaps 65 --tile-rows 3
python run.py N --backend gmp --max-width W --max-gaps B --tile-rows T
python benchmark.py
```

Default gap budget remains min(floor(sqrt(N))+1,W^2). Explicit positive
--max-gaps and --tile-rows values allow a rectangular search beyond
W^2 with bounded tile storage. The driver returns a proper factor,
a complete prime certificate, or an explicit unknown. Positive width,
gap and tile parameters are assumed (the tile argument is experimental).

GMP uses the public mpz ABI through ctypes; Python arbitrary precision
is the portable backend. SymPy is used only for the external input
generator / audit, not by run.py. The benchmark uses POSIX wait4,
GNU timeout, and a 7 GiB per-process virtual-address-space limit.
Prime family and closure proofs from v0.9 and v0.9.1 remain applicable.

The public manifest and original hashes were committed before execution.
The harness amendment and initial startup failure are preserved; all
solver sources and sample parameters were unchanged.

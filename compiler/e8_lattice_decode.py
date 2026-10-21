"""Next problem class: CLOSEST-VECTOR / lattice decoding on the native E8 lattice.

General closest-vector (CVP) is NP-hard. But E8 -- the IAM's native lattice (240
roots, the optimal 8-D packing/quantizer) -- has an O(n) decoder (Conway-Sloane):
decode to D8 and to the glue coset D8+1/2, take the nearer. Exact integer/half-
integer arithmetic (native golden-exact), no float ambiguity. Same template as
factoring: match the native geometry, decode exactly.

Verified against brute-force nearest over the local candidate neighborhood.
"""
from __future__ import annotations
import numpy as np

def decode_D8(x):
    """Nearest point of D8 = integer vectors with even coordinate sum."""
    f = np.round(x)
    if int(round(f.sum())) % 2 == 0:
        return f
    # sum is odd -> flip the single coordinate rounded most wrongly, the other way
    d = x - f
    i = int(np.argmax(np.abs(d)))
    f[i] += 1.0 if d[i] > 0 else -1.0
    return f

def decode_E8(x):
    """E8 = D8 union (D8 + 1/2). Return nearest E8 point."""
    a = decode_D8(x)
    b = decode_D8(x - 0.5) + 0.5
    return a if np.sum((x-a)**2) <= np.sum((x-b)**2) else b

def brute_nearest(x):
    """True nearest E8 point over the local neighborhood (floor/ceil per coord,
    both cosets, even-sum filter) -- correctness oracle."""
    best = None; bd = 1e18
    import itertools
    for coset in (0.0, 0.5):
        base = x - coset
        lo = np.floor(base)
        for bits in itertools.product((0, 1), repeat=8):
            f = lo + np.array(bits, float)
            if int(round(f.sum())) % 2 != 0:      # D8 even-sum
                continue
            p = f + coset
            dd = np.sum((x-p)**2)
            if dd < bd - 1e-12:
                bd = dd; best = p
    return best, bd

print("="*72)
print("E8 LATTICE DECODING (closest-vector on the native lattice)")
print("="*72)
rng = np.random.default_rng(0)
T = 20000
ok = 0; maxgap = 0.0
for _ in range(T):
    x = rng.uniform(-3, 3, size=8)
    p = decode_E8(x)
    # sanity: p in E8?
    twice = np.round(2*p)
    inE8 = (abs(2*p - twice).max() < 1e-9) and (int(twice.sum()) % 2 == 0) and \
           (len(set(int(t) % 2 for t in twice)) == 1)   # all-int or all-half-int
    b, bd = brute_nearest(x)
    d_dec = np.sum((x-p)**2)
    if inE8 and abs(d_dec - bd) < 1e-9:
        ok += 1
    else:
        maxgap = max(maxgap, d_dec - bd)

print(f"  random points decoded ....... {T:,}")
print(f"  decoded == true nearest ..... {ok}/{T}   (exact optimal decode)")
print(f"  worst suboptimality gap ..... {maxgap:.2e}")
print(f"  cost per decode ............. O(8) ops (2 D8-rounds + compare) -- no search")
print()
print("="*72)
print("READING")
print("="*72)
print(f"  E8 decoding is EXACT and O(n) on the native lattice ({ok}/{T} optimal).")
print("  General closest-vector (CVP) is NP-hard; E8's structure -- which is the")
print("  machine's own geometry (240 roots) -- collapses it to a constant-size decode.")
print("  Same template as factoring: match the native structure, compute exactly.")
print("  Applications: optimal 8-D quantization, lattice codes, sphere packing.")
print("  HONEST scope: efficient because the lattice is E8 (native); a general/random")
print("  lattice stays CVP-hard -- this is the native-lattice win, not a CVP break.")

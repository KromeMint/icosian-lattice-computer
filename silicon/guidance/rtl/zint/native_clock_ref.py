#!/usr/bin/env python3
"""native_clock_ref.py -- the HOST oracle for the clock: the integer Y pair the readout emits
at each tick, and Kepler's exact time. Shared by the generator and the checks so there is ONE
source of truth (M83: a hand-typed constant is a second source of truth)."""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "..", ".."))
import sys, os, math
import numpy as np
sys.path.insert(0, _os.path.join(_ROOT, "silicon/guidance/exact"))
sys.path.insert(0, _os.path.join(_ROOT, "plate1"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
STEP_DEG = 84.0

def ref_series(a_km, mu, ecc, seed_node=97, WP=10):
    """returns (kepler times, integer Y pairs, R0, integer X pairs). ⛔ X IS NEEDED: the clock
    correction is CX*X + CY*Y because the readout basis is rotated by omega-bar from the apse
    frame, and sin E lives in the apse frame."""
    import gen_zorbit as G
    b = G.build(seed_node=seed_node, ecc=ecc, WS=WP, WP=WP, rot=0, lit_margin=200.0)
    PHIF = (1 + math.sqrt(5)) / 2
    n = math.sqrt(mu / a_km**3)
    ts, Ys, Xs = [], [], []
    R0 = None
    for (k, num, comp, X, Y) in b["out"]:
        Ys.append((Y[0], Y[1])); Xs.append((X[0], X[1]))
        if R0 is None:
            R0 = math.hypot(X[0] + X[1]*PHIF, Y[0] + Y[1]*PHIF)
        E = math.radians(STEP_DEG*k)
        ts.append((E - ecc*math.sin(E))/n)
    return ts, Ys, R0, Xs

#!/usr/bin/env python3
# RECURRENCE sieve on the dynamic-memory substrate -- the SCALABLE architecture for Benchmark #1.
#
# The spatial sieve (sieve72) instantiates one hardware cell per candidate (8640 cells) -> the resource /
# host-synth-RAM wall (OOM'd at 8640; larger windows do not build). This version uses the framework's native
# move instead: a FIXED small resident set that TICKS THROUGH the window.
#
#   * resident set = the 8 wheel-30 SPOKES (residues coprime to 30). 2,3,5 are handled structurally by the
#     wheel; the spokes are the only candidates that can be prime (>5).
#   * each spoke carries c7,c11,c13 = n mod {7,11,13} (engineered lanes; 7,11,13 have no order in 2I).
#   * TICK = advance one wheel-turn (+30): the H30 equatorial transport, i.e. "advance to the next integer"
#     for every residue at once (the recurrence -- no divisibility recompute). WINDOW = number of ticks.
#   * MARK = reversible flag (composite by 7/11/13), the persistent dynamic-memory lane (recall at t=0 mod 30).
#   * cross-cell survivor aggregation -> the perpendicular icosidodecahedron fiber (Re=0, 30 nodes threading
#     all 4 tick-cells) in the RTL; here just a list.
#
# Cell count is FIXED (8) regardless of window; larger windows cost only more ticks, not more logic/memory.
# Correct pre-filter: ZERO false negatives (no prime is ever struck). Verified vs an independent oracle.
import time

SPOKES = [1, 7, 11, 13, 17, 19, 23, 29]     # the 8 residues coprime to 30 (the equatorial survivor-lanes)
CARRIED = [7, 11, 13]

def is_prime(n):
    if n < 2: return False
    i = 2
    while i*i <= n:
        if n % i == 0: return False
        i += 1
    return True

def recurrence_sieve(N0, Nmax):
    """8 resident spoke-cells tick through [N0, Nmax). Returns (survivors, ticks)."""
    n = {}                                  # each spoke's current candidate >= N0
    for s in SPOKES:
        k0 = (N0 - s + 29) // 30
        while 30*k0 + s < N0: k0 += 1
        n[s] = 30*k0 + s
    c = {s: {p: n[s] % p for p in CARRIED} for s in SPOKES}   # carried residues (the dynamic-memory state)
    survivors = [p for p in (2, 3, 5) if N0 <= p < Nmax]      # 2,3,5 survive the wheel by exemption
    ticks = 0
    active = True
    while active:
        active = False; ticks += 1
        for s in SPOKES:
            if n[s] >= Nmax: continue
            active = True
            struck = any(c[s][p] == 0 and n[s] != p for p in CARRIED)   # composite by 7/11/13
            if not struck: survivors.append(n[s])
            n[s] += 30                                         # TICK: advance to next integer on this spoke
            for p in CARRIED: c[s][p] = (c[s][p] + 30) % p     # recurrence: residues advance, never recomputed
    return sorted(survivors), ticks

if __name__ == "__main__":
    for N0, Nmax, label in [(2, 8642, "[2,8642) silicon window"), (2, 300002, "[2,300002) 300k"),
                            (2, 3000002, "[2,3000002) 3M")]:
        t = time.time(); surv, ticks = recurrence_sieve(N0, Nmax); dt = time.time() - t
        primes = [x for x in range(N0, Nmax) if is_prime(x)]
        sset = set(surv); fn = [p for p in primes if p not in sset]
        print(f"{label}: resident cells={len(SPOKES)} (FIXED)  ticks={ticks}  survivors={len(surv)}  "
              f"primes={len(primes)}  false_neg={len(fn)} {'PASS' if not fn else 'FAIL'}  "
              f"yield={100*len(primes)/len(surv):.1f}%  reduction={(Nmax-N0)/len(surv):.2f}x  ({dt*1000:.0f} ms)")

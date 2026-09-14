#!/usr/bin/env python3
"""
Benchmark #1, M0 -- the bit-exact software reference sieve (also the RTL shadow model).

Native wheel-30 (2,3,5) rides the tick phase: a candidate n's phase phi = n mod 30 IS (n mod 2, n mod 3,
n mod 5) by CRT (the tick period 30 = the chiral left(5) x right(6=2.3) clock). Divisibility by 2/3/5 is a
combinational read of phi. Carried counters c_p = n mod p for p in {7,11,13} extend the wheel (engineered,
persistent -- NOT carrier holonomy; 7,11,13 have no order in 2I).

RECURRENCE: one tick increments every residue by +1 (phi mod 30; c_p mod p), coherently -- advancing to the
next integer WITHOUT recomputing any divisibility. That is the architecture's native move.

MARK: composite marking is a reversible OR into a dedicated flag lane (no candidate is erased -> respects the
no-erasure invariant COH-1).

INTEGRITY (fold-parity): each logical candidate is mirrored on an antipodal partner; the invariant
mirror == original is the op_FOLD "compare against the mirror" check; a single-cell fault breaks it.

Metrics: exactness (survivors' primes == ground-truth primes, ZERO false negatives at the sieve), fault
detection, effort (ticks/candidate). No CPU wall-clock comparison.
"""
CARRIED = [7, 11, 13]                 # P_carried; native wheel handles 2,3,5
N0, B = 2, 4320                       # window [N0, N0+B); B = 4320 (integrity-mode batch)

def is_prime(n):                      # exact off-machine oracle (trial division; window is small)
    if n < 2: return False
    i = 2
    while i*i <= n:
        if n % i == 0: return False
        i += 1
    return True

class Cell:
    """One resident candidate: the phase + carried counters + mark lane. Mirrors the RTL per-node state."""
    __slots__ = ("phi", "c", "mark")
    def __init__(self, n):
        self.phi = n % 30                       # native (2,3,5) via CRT
        self.c   = {p: n % p for p in CARRIED}  # carried residues
        self.mark = 0                           # composite flag lane
    def tick(self):                             # the recurrence: advance to the next integer, no recompute
        self.phi = (self.phi + 1) % 30
        for p in CARRIED: self.c[p] = (self.c[p] + 1) % p
    def flags(self, n):                         # divisibility flags read from state (n only to exempt n==p)
        f = {}
        for p in (2, 3, 5):  f[p] = (self.phi % p == 0)
        for p in CARRIED:    f[p] = (self.c[p] == 0)
        return f
    def sieve_step(self, n):                    # mark composite iff a carried/native prime p<n divides n
        for p, hit in self.flags(n).items():
            if hit and p < n: self.mark = 1     # reversible OR into the flag lane

# ---- 1. RECURRENCE check: tick(seed(n)) has the residues of (n+1) ----
rec_bad = 0
for n in range(N0, N0 + 200):
    c = Cell(n); c.tick(); ref = Cell(n + 1)
    if c.phi != ref.phi or c.c != ref.c: rec_bad += 1
print(f"1. RECURRENCE  tick == increment-to-next-integer over 200 samples: mismatches={rec_bad} -> {'exact' if rec_bad==0 else 'FAIL'}")

# ---- 2. SIEVE the window ----
cells = {n: Cell(n) for n in range(N0, N0 + B)}
struck_235 = 0
for n, c in cells.items():
    f = c.flags(n)
    if any(f[p] and p < n for p in (2, 3, 5)): struck_235 += 1
    c.sieve_step(n)
survivors = [n for n, c in cells.items() if not c.mark]
true_primes = [n for n in range(N0, N0 + B) if is_prime(n)]
false_neg = [p for p in true_primes if cells[p].mark]     # a prime wrongly struck -> must be empty
finals = [n for n in survivors if is_prime(n)]            # off-machine exact test on survivors
print(f"2. SIEVE  window [{N0},{N0+B}) = {B} candidates")
print(f"   wheel-30 (2,3,5) struck {struck_235} ({100*struck_235//B}% for free); survivors after {{2,3,5}}u{CARRIED} = {len(survivors)}")
print(f"   FALSE NEGATIVES (primes wrongly struck) = {len(false_neg)}  -> {'none' if not false_neg else 'FAIL'}")
print(f"   final test on survivors -> {len(finals)} primes; ground-truth primes in window = {len(true_primes)};"
      f" match = {finals == true_primes}")

# ---- 3. FOLD-PARITY integrity: mirror + fault detection ----
mirror = {n: Cell(n) for n in range(N0, N0 + B)}          # antipodal partners (same logical candidate)
for n in range(N0, N0 + B): mirror[n].mark = cells[n].mark
viol0 = sum(1 for n in range(N0, N0+B) if (cells[n].phi, cells[n].c, cells[n].mark) != (mirror[n].phi, mirror[n].c, mirror[n].mark))
fn = N0 + 101; mirror[fn].c[7] = (mirror[fn].c[7] + 1) % 7 # inject a single-cell fault on the mirror
viol1 = sum(1 for n in range(N0, N0+B) if (cells[n].phi, cells[n].c, cells[n].mark) != (mirror[n].phi, mirror[n].c, mirror[n].mark))
print(f"3. FOLD-PARITY  invariant violations pre-fault={viol0} (0 = mirror holds); post single-cell fault={viol1} -> {'DETECTED' if viol1>0 else 'missed'}")

# ---- 4. EFFORT ----
print(f"4. EFFORT  native residues O(1)/tick; carried = {len(CARRIED)} adds/tick; sieve is 1 pass over {B} cells."
      f"  (architecture demonstrator -- exactness/integrity, not CPU wall-clock)")

ok = (rec_bad==0 and not false_neg and finals==true_primes and viol0==0 and viol1>0)
print(f"\nVERDICT: {'PASS' if ok else 'FAIL'} -- native wheel-30 by recurrence, carried {CARRIED}, reversible mark, fold-parity integrity, exact vs oracle.")

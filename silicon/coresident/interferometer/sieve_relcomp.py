#!/usr/bin/env python3
# Point the SHA perm-perturbation finding at Benchmark #1 (wheel-30 sieve): replace the sieve's raw
# absolute-equality integrity check (mirror==original) with the RELATIVE-GROUP-ELEMENT comparator.
# Finding: the faithful, position-invariant, lossless way to compare two carrier states is g = orig^{-1}.mirror
# (absolute marginals are blind; the relative element sees everything). For a correct antipodal mirror,
# g == the -1 element for EVERY cell. Its property: g is INVARIANT under global left-multiplication, so a
# drifted/rotated readout frame false-alarms a raw-equality check but leaves the relative comparator clean.
# Demo: (1) clean pass, (2) single-cell fault caught+pinpointed, (3) frame drift: raw check false-alarms on
# all cells, relative check certifies clean AND still catches the fault.
import os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
def lp(fn): return np.array([int(x,16) for x in open(os.path.join(HERE,fn)).read().split()],dtype=np.int64)
CAY=lp('cayley.hex').reshape(120,120); INV=lp('rom_inv.hex'); NEG=lp('rom_neg.hex'); TICK=lp('rom_tick.hex')
IDENT=119
def orbit(p,Kn):
    o=[np.arange(120)]
    for _ in range(1,Kn): o.append(p[o[-1]])
    return o
CK=orbit(TICK,30)                 # C^phi
NEG1=NEG[IDENT]                    # the -1 element (antipode of identity)
CARRIED=[7,11,13]; N0,B=2,4320
class Cell:
    __slots__=("phi","c","mark","node")
    def __init__(s,n):
        s.phi=n%30; s.c={p:n%p for p in CARRIED}; s.mark=0
        s.node=int(CK[s.phi][IDENT])          # candidate phase -> carrier node C^phi
cells={n:Cell(n) for n in range(N0,N0+B)}
orig=np.array([cells[n].node for n in range(N0,N0+B)],dtype=np.int64)
mir =NEG[orig]                                # antipodal mirror partner (q -> -q)
def relcmp(o,m): return CAY[INV[o],m]         # relative element g = o^{-1}.m  (position-invariant, lossless)
def certify(o,m):                             # returns (latch, offending indices) : g must == NEG1 for all
    g=relcmp(o,m); bad=np.where(g!=NEG1)[0]; return (1 if len(bad) else 0), bad
print(f"SIEVE integrity via RELATIVE-ELEMENT comparator (window [{N0},{N0+B}), {B} mirrored cells). -1 elt = node {NEG1}.")
# (1) clean
lat,bad=certify(orig,mir)
print(f"1. CLEAN pass         : relative g == -1 for all {B} cells? latch={lat}  ({'CERTIFIED' if lat==0 else 'FALSE ALARM'})")
# (2) single-cell fault on the mirror
fi=1234; mfault=mir.copy(); mfault[fi]=CAY[mfault[fi],TICK[IDENT]]   # nudge one mirror cell by one tick
lat,bad=certify(orig,mfault)
print(f"2. SINGLE-CELL FAULT  : latch={lat}  offending cells={bad.tolist()}  (expect exactly [{fi}])")
# (3) global frame drift: left-multiply EVERY node by a random generator k (the readout frame rotates)
k=57
oD=CAY[k,orig]; mD=CAY[k,mir]                 # drifted frame, no actual fault
raw_falsealarm=int((oD!=orig).sum())          # raw ABSOLUTE-equality check vs the pristine reference
latD,badD=certify(oD,mD)
print(f"3. FRAME DRIFT (left-mult by gen {k}, NO fault):")
print(f"     raw absolute-equality check: {raw_falsealarm}/{B} cells now 'differ' -> {raw_falsealarm} FALSE ALARMS")
print(f"     relative-element check     : latch={latD}  ({'CERTIFIED clean (frame-invariant)' if latD==0 else 'alarm'})")
# (3b) drift + a real fault -> relative check must still catch it
mDf=mD.copy(); mDf[fi]=CAY[mDf[fi],TICK[IDENT]]
latDf,badDf=certify(oD,mDf)
print(f"     drift + 1 fault            : latch={latDf}  offending={badDf.tolist()}  (relative check still pinpoints under drift)")
print("\n=> the perm-perturbation comparator gives the sieve a FRAME-INVARIANT, lossless on-chip self-cert:")
print("   survives readout-frame rotation that breaks raw equality, and still catches any single-cell fault.")

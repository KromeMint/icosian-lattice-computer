#!/usr/bin/env python3
"""
compare216.py -- the PRIMARY gate for a 216 board run: ILA CSV vs an independent oracle.

The on-chip eq/nz are a second witness. This is the first one, and it is out-of-band: the
oracle is built here from scaled_perm_coupled_rd.sv's route table and the FF-INIT rule, not
from anything the board reports.

⚠ THE 3-CYCLE SKEW. idx advances every clock; the readout is 3 registers deep (per-plate pw,
  cell rd_q, array q1). So rd_q(t) is the label for idx(t-3). The CSV carries both per sample,
  so alignment is exact. Samples within 3 of a tick change are dropped -- the index they refer
  to belongs to the previous checkpoint.

⛔ SELF-TEST. Run with --selftest and NO board: it builds a perfect synthetic capture (must
  give 0 mismatches) and a capture with ONE label corrupted (must be caught). A comparator
  that has never failed on purpose cannot be trusted to pass.
"""
import csv, os, re, sys, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
NB, NCELL, NPL, NNODE = 7, 36, 6, 120
SKEW = 3

def routes():
    src  = open(os.path.join(HERE, "scaled_perm_coupled_rd.sv")).read()
    body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
    local, cross = [], []
    for line in body.splitlines():
        m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
        if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
        m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
        if m: local.append((int(m.group(2)), int(m.group(1))))
    assert len(local)+len(cross) == 120, f"parsed {len(local)+len(cross)} routes, want 120"
    return local, cross

LOCAL, CROSS = routes()

def cell_perm():
    N = NPL*NNODE
    p = [-1]*N
    for pl in range(NPL):
        for s,d in LOCAL: p[pl*NNODE+s] = pl*NNODE+d
        for s,d in CROSS: p[pl*NNODE+s] = ((pl+1)%NPL)*NNODE+d
    assert -1 not in p
    return p
PERM = cell_perm()

def seed(cell):
    return [ (cell*6+pl)%128 if k==0 else (cell*6+pl)//128 if k==1 else ((k*37)+11)%128
             for pl in range(NPL) for k in range(NNODE) ]

def state_at(cell, t):
    s = seed(cell)
    for _ in range(t):
        nxt = [0]*len(s)
        for i in range(len(s)): nxt[PERM[i]] = s[i]
        s = nxt
    return s

def parse(path):
    rows = list(csv.reader(open(path)))
    hdr_i = next(i for i,r in enumerate(rows) if any("probe0" in c for c in r))
    hdr = rows[hdr_i]
    def col(pat):
        for i,c in enumerate(hdr):
            if pat in c: return i
        raise KeyError(f"no column matching {pat} in {hdr}")
    ci = {k: col(f"probe{n}") for k,n in
          (("q",0),("idx",1),("tick",2),("eqnz",3),("cell",4))}
    def num(v):
        v = v.strip()
        if v.lower().startswith("0x"): return int(v,16)
        if re.fullmatch(r"[01]+", v) and len(v) > 1: return int(v,2)
        return int(v)
    out = []
    for r in rows[hdr_i+1:]:
        if len(r) <= max(ci.values()) or not r[ci["q"]].strip(): continue
        try: out.append({k: num(r[i]) for k,i in ci.items()})
        except ValueError: continue
    return out

def compare(samples, label):
    if len(samples) <= SKEW:
        print(f"{label}: NOT MEASURED -- only {len(samples)} samples, need > {SKEW}")
        return None
    checked = bad = dropped = 0
    firsts = []
    for t in range(SKEW, len(samples)):
        now, then = samples[t], samples[t-SKEW]
        if now["tick"] != then["tick"]:
            dropped += 1; continue
        cell = then["cell"]
        idx  = then["idx"]
        if idx >= NPL*NNODE: dropped += 1; continue
        want = state_at(cell, now["tick"])[idx]
        checked += 1
        if now["q"] != want:
            bad += 1
            if len(firsts) < 5:
                firsts.append(f"    t={now['tick']:2d} cell={cell} plate={idx//120} node={idx%120}"
                              f" read={now['q']} want={want}")
    print(f"{label}: {checked} labels checked, {bad} mismatches, {dropped} dropped at boundaries")
    for f in firsts: print(f)
    return bad

def synth(cell, ticks=(0,15,30), corrupt=None):
    """A capture the hardware would produce if it were perfect.
    Sample t carries idx(t) and q = label(idx(t-SKEW)) -- the same skew the FSM creates."""
    s = []
    for tk in ticks:
        st = state_at(cell, tk)
        for t in range(NPL*NNODE + SKEW):
            idx_now  = min(t, NPL*NNODE - 1)
            idx_then = t - SKEW
            val = st[idx_then] if 0 <= idx_then < NPL*NNODE else 0
            s.append({"q": val, "idx": idx_now, "tick": tk, "eqnz": 0, "cell": cell})
    if corrupt is not None:
        s[corrupt]["q"] = (s[corrupt]["q"] + 1) % 128
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csvs", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        print("=== SELF-TEST (no board needed) ===")
        good = compare(synth(7), "positive control (perfect synthetic capture)")
        bad  = compare(synth(7, corrupt=400), "negative control (one label corrupted)")
        ok = (good == 0) and (bad is not None and bad > 0)
        print()
        print("SELF-TEST", "PASS -- comparator detects a single corrupted label" if ok
              else f"FAIL -- good={good} (want 0) bad={bad} (want >0)")
        return 0 if ok else 1

    if not a.csvs:
        print("usage: compare216.py <cap_cell*.csv> ...   |   compare216.py --selftest")
        return 2
    total = 0
    for p in a.csvs:
        n = compare(parse(p), os.path.basename(p))
        if n is None: return 1
        total += n
    print()
    print(f"VERDICT = {'PASS' if total == 0 else 'FAIL'}  ({total} mismatches across {len(a.csvs)} captures)")
    return 0 if total == 0 else 1

if __name__ == "__main__":
    sys.exit(main())

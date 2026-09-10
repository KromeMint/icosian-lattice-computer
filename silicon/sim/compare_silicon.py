#!/usr/bin/env python3
# Compare one silicon ILA capture against the sim scan-15 reference.
# Usage: compare_silicon.py <csv> <label>
# PASS = every sample is an antipode value AND the stream is an exact cyclic
# rotation of the sim's 120-value sequence (node i = -vertex_i, in order).
import csv, sys

csv_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/scan15_capture.csv"
label    = sys.argv[2] if len(sys.argv) > 2 else csv_path

exp = {}
with open("/tmp/expected_scan15.txt") as f:
    for line in f:
        p = line.split()
        if len(p) == 4 and p[0] == "EXP":
            exp[int(p[1])] = (p[2].lower(), p[3].lower())
N = len(exp)
exp_seq = [exp[i] for i in range(N)]
val_to_idx = {v: i for i, v in enumerate(exp_seq)}

sil = []
try:
    with open(csv_path) as f:
        r = csv.reader(f)
        header = next(r); next(r)
        qi = header.index("rd_q[127:0]"); si = header.index("rd_s[15:0]")
        for row in r:
            sil.append((row[qi].lower().zfill(32), row[si].lower().zfill(4)))
except Exception as e:
    print(f"FREQ_RESULT {label} ERROR no-capture ({e})")
    sys.exit(2)

if not sil:
    print(f"FREQ_RESULT {label} ERROR empty-capture")
    sys.exit(2)

unknown = sum(1 for v in sil if v not in val_to_idx)
phase = val_to_idx.get(sil[0])
mism = 0
if phase is not None:
    for k, v in enumerate(sil):
        if v != exp_seq[(phase + k) % N]:
            mism += 1
seen = len(set(v for v in sil if v in val_to_idx))
ok = (unknown == 0 and mism == 0 and seen == N)
print(f"FREQ_RESULT {label} samples={len(sil)} match={len(sil)-mism}/{len(sil)} "
      f"unknown={unknown} distinct={seen}/{N} VERDICT={'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)

#!/usr/bin/env python3
# Co-resident cross-certification: prove the ARITHMETIC map (C) and the PERMUTATION map (sigma)
# are the SAME group element, from one silicon capture.
#   ARITH  : rd_q sweep == antipode value set, all 120 distinct  -> C^15 = -I
#   PERM   : perm_label sweep == {0..119}, all distinct, == antipode map -> sigma^15 = antipode
#   CROSS  : per sample, value_to_index[rd_q] == perm_label       -> sigma and C are one object
# The cross check is phase-independent: one rd_idx drives both probes each sample.
import csv, sys, os, json

HERE = os.path.dirname(os.path.abspath(__file__))
# Staged as a flat run folder, this script found capture/oracle as its own siblings.
# In the repository they live in three different places, so resolve them where they
# actually are — otherwise a clean checkout fails with FileNotFoundError. Same defect
# and same fix as tb/test_prime_group.py. Repaired 102220Z SEP 26 (AIO).
SILICON  = os.path.dirname(HERE)                       # silicon/
REPO     = os.path.dirname(SILICON)                    # repository root
csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SILICON, "captures", "capture_cores.csv")
label    = sys.argv[2] if len(sys.argv) > 2 else "coresident"

oracle   = json.load(open(os.path.join(REPO, "sim", "generated", "carrier_oracle.json")))
ANTIPODE = oracle["antipode"]                      # antipode[i] = node index of -vertex_i
N = len(ANTIPODE)                                  # 120

# value_to_index: expected[i].rd_q is -vertex_i = vertex_{antipode(i)} -> that value's node index
v2i = {}
exp_vals = {}
with open(os.path.join(HERE, "expected_scan15.txt")) as f:
    for line in f:
        p = line.split()
        if len(p) == 4 and p[0] == "EXP":
            i = int(p[1]); q = p[2].lower().zfill(32)
            v2i[q] = ANTIPODE[i]
            exp_vals[i] = q
antipode_valset = set(v2i.keys())                  # the 120 antipode values

# read the capture
rows = []
with open(csv_path) as f:
    r = csv.reader(f)
    header = next(r); next(r)                      # header + radix line
    qi = header.index("rd_q[127:0]")
    si = header.index("rd_s[15:0]")
    pi = header.index("perm_label[6:0]")
    for row in r:
        rows.append((row[qi].lower().zfill(32), int(row[pi], 16)))
if not rows:
    print(f"CORES_RESULT {label} ERROR empty-capture"); sys.exit(2)

# ---- ARITH: every value an antipode value; 120 distinct present ----
arith_unknown = sum(1 for q, _ in rows if q not in antipode_valset)
arith_distinct = len(set(q for q, _ in rows if q in antipode_valset))
arith_ok = (arith_unknown == 0 and arith_distinct == N)

# ---- PERM: every label in range; 120 distinct; set == {0..119} ----
labels = [p for _, p in rows]
perm_bad = sum(1 for p in labels if not (0 <= p < N))
perm_distinct = len(set(p for p in labels if 0 <= p < N))
perm_ok = (perm_bad == 0 and perm_distinct == N and set(labels) == set(range(N)))

# ---- CROSS: per sample, index-of(value) == permutation label ----
cross_match = 0; cross_seen = 0
for q, p in rows:
    if q in v2i:
        cross_seen += 1
        if v2i[q] == p:
            cross_match += 1
cross_ok = (cross_seen == len(rows) and cross_match == len(rows))

ok = arith_ok and perm_ok and cross_ok
print(f"CORES_RESULT {label} samples={len(rows)}")
print(f"  ARITH  unknown={arith_unknown} distinct={arith_distinct}/{N}  -> {'PASS' if arith_ok else 'FAIL'}")
print(f"  PERM   bad={perm_bad} distinct={perm_distinct}/{N} setEQ={set(labels)==set(range(N))}  -> {'PASS' if perm_ok else 'FAIL'}")
print(f"  CROSS  value-index==perm-label {cross_match}/{len(rows)}  -> {'PASS' if cross_ok else 'FAIL'}")
print(f"  VERDICT = {'PASS  (sigma and C are one group element on silicon)' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)

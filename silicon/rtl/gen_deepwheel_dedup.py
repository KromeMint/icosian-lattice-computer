#!/usr/bin/env python3
# ============================================================================================
# Emit sieve_dwd{k}.sv -- the DEEPWHEEL FINDER WITH THE 8x SPOKE REDUNDANCY REMOVED.
#
# WHY THIS EXISTS. silicon/rtl/BENCHMARKS.md names this, verbatim, as "the next optimization,
# not yet built": every counter-prime is instantiated ONCE PER SPOKE (443 x 8 = 3,544 physical
# counters at 10^7, 86,294 LUT = 74% of the chip), yet all 8 spokes advance by the SAME +30 and
# sit at FIXED OFFSETS. The baseline generator is gen_deepwheel.py; it is NOT modified and its
# output remains the measured anchor.
#
# THE ALGEBRA, WHICH IS EXACT AND NOT AN ESTIMATE.
#   The baseline holds, per (spoke g, prime p_j):   c[g][j](t) = (SPOKE[g] + 30t) mod p_j
#   The t-dependence is SPOKE-INDEPENDENT. Define the one shared base counter
#                                          b[j](t)   = (30t) mod p_j          b[j](0) = 0
#   then                                   c[g][j]   = (b[j] + SPOKE[g]) mod p_j
#   so the strike test c[g][j] == 0 becomes
#                                          b[j] == (p_j - SPOKE[g] mod p_j) mod p_j
#   whose right-hand side is a COMPILE-TIME CONSTANT. One register+adder per prime; eight
#   constant equality compares. The counters do not need to exist per spoke at all.
#
# TWO THINGS THAT HAD TO BE CHECKED BEFORE THIS IS SOUND -- both verified, both recorded here
# because a sharing optimization that is wrong about WHEN A VALUE IS READ is the classic way to
# lose exactness silently:
#
#   (1) THE PER-SPOKE FREEZE IS UNOBSERVABLE. The baseline gates each counter on
#       `n[g] < NMAX`, so spokes stop at different ticks and a single shared base cannot
#       reproduce the frozen values. It does not have to: surv[g] is ANDed with `alive`, which
#       is false the moment n[g] >= NMAX, so a dead spoke's strike is never read. Therefore the
#       base counter may advance UNCONDITIONALLY in S_RUN. Before freeze the two agree exactly;
#       after freeze the difference is not sampled.
#
#   (2) THE SELF-EXCLUSION `n[g] != p_j` IS LIVE ON EXACTLY ONE SPOKE PER PRIME. SPOKE is the
#       eight residues coprime to 30, so every prime p>5 lies in exactly one class; n[g] == p
#       can only ever happen on that one spoke, at tick (p - SPOKE[g])/30. The other 7 x NP
#       wide comparators are identically TRUE. This script COMPUTES the owning spoke and
#       ASSERTS uniqueness (assert_owner_unique) rather than assuming it.
#
# CONSTANTS ARE EMITTED AS LITERALS IN THE SOURCE, NOT AS localparam ARRAY LOOKUPS. Standing
# rule, paid for once already: a merely PARAMETERISED index still cost 48 DSP48E2 where the
# literal folded to zero. It matters WHERE a constant lives, not that it is constant.
#
# STAGE DISCIPLINE -- ONE VARIABLE PER BUILD:
#   stage A  (default)  counter de-duplication only. Widths stay at the baseline's uniform CW
#                       so the LUT/FF delta is attributable to de-duplication ALONE.
#   stage A2 (--narrow) additionally give each prime its own exact width. Separate build.
#   stage B  (not here) pipeline the NP-input strike OR tree. That, and only that, is what the
#                       doc expects to recover fmax (301 -> 192 MHz is a FAN-IN drift). This
#                       script leaves the OR combinational, so fmax is NOT predicted to move.
#
# NEGATIVE CONTROL: --break-selfexcl emits a deliberately wrong design (self-exclusion dropped),
# which must FAIL the count/chk gate. A testbench that cannot fail is a ritual, not a test.
# ============================================================================================
import sys, math, argparse

ap = argparse.ArgumentParser()
ap.add_argument("nmax", nargs="?", default="1000000")
ap.add_argument("--narrow", action="store_true", help="stage A2: per-prime exact counter width")
ap.add_argument("--break-selfexcl", action="store_true", help="NEGATIVE CONTROL: must FAIL")
ap.add_argument("--tag", default=None, help="override module tag")
a = ap.parse_args()
NMAX = int(float(a.nmax))

def primes_upto(hi):
    s = bytearray([1]) * hi; s[0] = s[1] = 0
    for i in range(2, int(hi**0.5) + 1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(hi) if s[i]]

root  = math.isqrt(NMAX)
TAG   = a.tag if a.tag else str(int(round(math.log10(NMAX))))
P     = [p for p in primes_upto(root + 1) if p > 5]
NP    = len(P)
SPOKE = [31, 7, 11, 13, 17, 19, 23, 29]
STEP  = [30 % p for p in P]
NW    = max(20, NMAX.bit_length() + 1)
CW    = max(p.bit_length() for p in P) + 1          # baseline uniform width
W     = [(p.bit_length() + 1) if a.narrow else CW for p in P]

# ---- the de-duplication constants: b[j] == KZ[g][j]  <=>  c[g][j] == 0 ----------------------
KZ = [[(p - (SPOKE[g] % p)) % p for p in P] for g in range(8)]

# ---- which spoke can ever satisfy n[g] == p_j, and is it unique? ----------------------------
OWNER = []
for p in P:
    owners = [g for g in range(8) if (p - SPOKE[g]) % 30 == 0 and p >= SPOKE[g]]
    OWNER.append(owners)
bad = [(P[j], OWNER[j]) for j in range(NP) if len(OWNER[j]) != 1]
if bad:
    sys.exit(f"ASSERT FAILED: self-exclusion owner not unique for {bad[:5]} "
             f"({len(bad)} of {NP}) -- the 7-of-8 pruning is NOT valid, do not emit")
OWNER = [o[0] for o in OWNER]
OWNER_TICK = [(P[j] - SPOKE[OWNER[j]]) // 30 for j in range(NP)]

# ---- cross-check the factorisation itself, independently of the RTL -------------------------
# For a sample of ticks, assert (b + SPOKE[g]) mod p == (SPOKE[g] + 30t) mod p for all g,j.
for t in list(range(64)) + [1000, 9999, 31337]:
    for j in range(NP):
        b = (30 * t) % P[j]
        for g in range(8):
            assert (b + SPOKE[g]) % P[j] == (SPOKE[g] + 30 * t) % P[j], "factorisation broken"
            assert ((SPOKE[g] + 30 * t) % P[j] == 0) == (b == KZ[g][j]), "KZ constant broken"

# ---- the oracle: the SAME reference recurrence the baseline generator bakes ------------------
def ref():
    n = SPOKE[:]; c = [[b % p for p in P] for b in SPOKE]
    count = 3; chk = 2
    while any(x < NMAX for x in n):
        for g in range(8):
            if n[g] < NMAX and n[g] > 5:
                struck = any(c[g][j] == 0 and n[g] != P[j] for j in range(NP))
                if not struck: count += 1; chk ^= (n[g] - 2)
        for g in range(8):
            if n[g] < NMAX:
                n[g] += 30
                for j in range(NP):
                    c[g][j] += STEP[j]
                    if c[g][j] >= P[j]: c[g][j] -= P[j]
    return count, chk & 0xFFFFFF
EXP_CNT, EXP_CHK = ref()
NTICKS = (NMAX + 29) // 30 + 2

MOD = f"sieve_dwd{TAG}" + ("_brk" if a.break_selfexcl else "")

o = []
o.append(f"""`timescale 1ns/1ps
// GENERATED by gen_deepwheel_dedup.py for NMAX={NMAX}.  STAGE {'A2 (narrow)' if a.narrow else 'A'}
//{'  *** NEGATIVE CONTROL BUILD: self-exclusion deliberately removed. MUST FAIL. ***' if a.break_selfexcl else ''}
// Deepwheel finder, 8 spokes, {NP} counter-primes 7<=p<={root}, survivors prime BY CONSTRUCTION.
// THE 8x SPOKE REDUNDANCY IS REMOVED: ONE base counter b[j] = (30t) mod p_j per prime, and the
// per-spoke strike test is a comparison of b[j] against a LITERAL constant
//        c[g][j] == 0   <=>   b[j] == (p_j - SPOKE[g] mod p_j) mod p_j
// Physical counters: {NP} (baseline: {8*NP}).
module {MOD} #(parameter int NMAX={NMAX}, parameter int NTICKS={NTICKS}) (
    input logic clk, rst, go, output logic [23:0] count, output logic [23:0] chk, output logic done );
    localparam int NSP=8, NP={NP};
    localparam logic [{NW-1}:0] NSEED [0:NSP-1] = '{{{",".join(f"{NW}'d{v}" for v in SPOKE)}}};

    logic [{NW-1}:0] n [0:NSP-1];
    typedef enum logic [1:0] {{S_WAIT,S_LOAD,S_RUN,S_DONE}} st_t; st_t st=S_WAIT;
    logic [23:0] tk;
    logic strike [0:NSP-1];
    logic surv   [0:NSP-1];
    logic [23:0] idx [0:NSP-1];

    // ---- THE SHARED BASE COUNTERS. One per prime. Advance UNCONDITIONALLY in S_RUN: a dead
    // ---- spoke's strike is masked by `alive`, so the baseline's per-spoke freeze is never read.
""")

for j, p in enumerate(P):
    w = W[j]
    o.append(f"    logic [{w-1}:0] b_{j};  // p={p} step={STEP[j]}\n")
o.append("\n")
for j, p in enumerate(P):
    w = W[j]
    o.append(f"""    always_ff @(posedge clk) begin
        if (st==S_LOAD) b_{j} <= {w}'d0;
        else if (st==S_RUN) begin
            automatic logic [{w-1}:0] nx = b_{j} + {w}'d{STEP[j]};
            b_{j} <= (nx >= {w}'d{p}) ? (nx - {w}'d{p}) : nx;
        end
    end
""")

o.append("\n    // ---- per-spoke strike: NP constant-equality compares against the shared base ----\n")
for g in range(8):
    o.append(f"    wire [{NP-1}:0] hv{g};\n")
    for j, p in enumerate(P):
        lit = f"{W[j]}'d{KZ[g][j]}"
        if (OWNER[j] == g) and not a.break_selfexcl:
            o.append(f"    assign hv{g}[{j}] = (b_{j} == {lit}) && (n[{g}] != {NW}'d{p});"
                     f"  // p={p} owns this spoke, self-strike suppressed at tick {OWNER_TICK[j]}\n")
        else:
            o.append(f"    assign hv{g}[{j}] = (b_{j} == {lit});\n")
    o.append(f"    assign strike[{g}] = |hv{g};\n")
    o.append(f"    wire alive{g} = (n[{g}] < NMAX[{NW-1}:0]) && (n[{g}] > {NW}'d5);\n")
    o.append(f"    assign surv[{g}] = (st==S_RUN) & alive{g} & ~strike[{g}];\n")
    o.append(f"    assign idx[{g}]  = n[{g}] - {NW}'d2;\n\n")

o.append(f"""    logic [3:0] pc; logic [23:0] xr;
    always_comb begin
        pc=4'd0; xr=24'd0;
        for (int i=0;i<NSP;i++) if (surv[i]) begin pc=pc+4'd1; xr=xr^idx[i]; end
    end
    integer q;
    always_ff @(posedge clk) begin
        if (rst) begin st<=S_WAIT; tk<=0; done<=1'b0; count<=24'd3; chk<=24'd2; end
        else case (st)
            S_WAIT: if (go) begin st<=S_LOAD; tk<=0; count<=24'd3; chk<=24'd2; done<=1'b0; end
            S_LOAD: begin
                for (q=0;q<NSP;q++) n[q]<=NSEED[q];   // base counters seed to 0 in their own blocks
                st<=S_RUN;
            end
            S_RUN: begin
                count<=count+{{20'd0,pc}}; chk<=chk^xr;
                for (q=0;q<NSP;q++) if (n[q]<NMAX[{NW-1}:0]) n[q]<=n[q]+{NW}'d30;
                if (tk==NTICKS-1) begin st<=S_DONE; done<=1'b1; end else tk<=tk+24'd1;
            end
            S_DONE: done<=1'b1;
            default: st<=S_WAIT;
        endcase
    end
endmodule
""")
open(f"{MOD}.sv", "w").write("".join(o))

tb = f"""`timescale 1ns/1ps
// GENERATED. Window [2,{NMAX}) -> expect count={EXP_CNT} (=pi(NMAX)), chk=0x{EXP_CHK:06x}.
// Oracle is the SAME reference recurrence gen_deepwheel.py bakes, so a wrong de-duplication
// algebra shows up here as a count/chk mismatch, not as a silent pass.
module tb_{MOD};
    logic clk=0; always #5 clk=~clk;
    logic rst, go; logic [23:0] count, chk; logic done;
    {MOD} dut(.clk,.rst,.go,.count,.chk,.done);
    initial begin
        rst=1; go=0; repeat(3) @(negedge clk); rst=0; @(negedge clk); go=1; @(negedge clk); go=0;
        wait(done); @(negedge clk); #1;
        $display("dwd [2,{NMAX}): count=%0d (exp {EXP_CNT})  chk=0x%06h (exp 0x{EXP_CHK:06x})  %s",
                 count, chk, (count==24'd{EXP_CNT} && chk==24'h{EXP_CHK:06x})?"PASS":"FAIL");
        $finish;
    end
endmodule
"""
open(f"tb_{MOD}.sv", "w").write(tb)

print(f"emitted {MOD}.sv + tb_{MOD}.sv")
print(f"  NMAX={NMAX} root={root} NP={NP} NW={NW} CW={CW} NTICKS={NTICKS}")
print(f"  physical counters: {NP}   baseline: {8*NP}   ratio: {8*NP/NP:.1f}x")
print(f"  counter FF bits: {sum(W)}   baseline: {8*NP*CW}   ratio: {8*NP*CW/sum(W):.2f}x")
print(f"  self-exclusion comparators: {0 if a.break_selfexcl else NP}   baseline: {8*NP}")
print(f"  oracle: pi={EXP_CNT} chk=0x{EXP_CHK:06x}")
print(f"  owner-unique assert: PASSED for all {NP} primes")
if a.break_selfexcl: print("  *** NEGATIVE CONTROL -- THIS BUILD MUST FAIL THE TB ***")

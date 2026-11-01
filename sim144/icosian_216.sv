// ============================================================================
// icosian_216.sv — the 216-plate array the seam derivation demands.
//
// WHY 216, derived (sim144/seam_demands_architecture.py):
//   T1  the ring fold must agree with the carrier fold C^15, which is a free central
//       involution => the plate-index fold f obeys 2f = 0 (mod N) => f = N/2, N even.
//   T2  the measured divisor-of-6 law keeps the tick order at 30 only for N | 6.
//       Intersect with "N even" => N in {2,6}. MAXIMAL CLEAN RING = 6, FOLD = +3.
//   T3  nesting the forced 6-cell three deep gives 6^3 = 216.
//   ⛔ T4 FAILED: [2T:Q8]=3 is NOT the hierarchy depth. Two different threes. 216 does
//      not rest on it.
//
// WHAT IS IN HERE, AND WHAT IS DELIBERATELY NOT:
//   ⚑ FRAMEWORK FUNDAMENTALS ONLY. Every data path is a PERMUTATION of 120 node slots
//     (prime_group_tick, generated from Lattice_geometry_generator.py) or an index
//     relabelling. There is NO adder, NO multiplier, NO comparator, NO magnitude logic
//     anywhere in the array. Arithmetic is not performed; it is where a perturbation
//     lands after k ticks.
//   ⛔ NO DSP CAN BE INFERRED because there is no `*`, `+` or `-` on any datapath signal.
//   ⛔ NO BRAM: all state is flip-flops, by construction.
//   ⛔ NO XOR PROBE. scaled_perm.sv used an XOR reduction over all 120 nodes to stop
//     Vivado trimming, and that tree is a large part of its ~589 LUT/plate. It is NOT
//     a readout. Here the readout is the Q8 SEAM ITSELF, which is the physically
//     meaningful port, so the LUT count is the array's and not a probe's.
//
// THE SEAM, derived: the 8 sigma-fixed page-0 nodes = Q8 = +-1, +-i, +-j, +-k.
//   In the generator's node numbering (sim144/seam_nodes.json, cross-confirmed against
//   the 231030Z selfcert census): 0, 45, 58, 59, 60, 61, 74, 119.
//   Only these can be SHARED between a plate and its inverse arm, because only these
//   carry the same value under the Galois involution. phi-lanes stay in-plate.
//
// ⚠ SEAM SEMANTICS IS A PARAMETER, NOT A CLAIM. The plate-welding doc states the Q8 bus
//   "folds across the ring by +3" but I have not read the exchange RULE. SEAM_MODE lets
//   the structure be measured honestly now and the semantics fixed later without a
//   rebuild. Mode 0 is the isolated control.
// ============================================================================

`default_nettype none

// ─── one 6-plate cell: a ring of 6 with the antipodal Q8 fold at +3 ──────────
module icosian_cell6 #(
    parameter int NB        = 7,   // bits per node slot
    parameter int SEAM_MODE = 1    // 0 = isolated (control), 1 = antipodal Q8 exchange
) (
    input  var logic              clk,
    input  var logic              rst,
    input  var logic              load,
    input  var logic              enable,
    input  var logic [6*120*NB-1:0] seed,
    output var logic [6*8*NB-1:0]   seam    // the Q8 bus, 8 nodes x 6 plates
);
    localparam int W = 120*NB;
    // the derived seam node indices, in the generator's numbering
    // ⛔ was: localparam int Q8 [0:7] = '{...}  -- iverilog -g2012 rejects an unpacked
    //   localparam array. A function is portable across iverilog, verilator and xsim.
    function automatic integer q8idx(input integer k);
        case (k)
            0: q8idx = 0;   1: q8idx = 45;  2: q8idx = 58;  3: q8idx = 59;
            4: q8idx = 60;  5: q8idx = 61;  6: q8idx = 74;  default: q8idx = 119;
        endcase
    endfunction

    logic [W-1:0] st_out [0:5];
    logic [W-1:0] st_in  [0:5];

    genvar p, q;
    generate
        for (p = 0; p < 6; p++) begin : plate
            prime_group_tick #(.NODE_BITS(NB)) u (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .state_in(st_in[p]), .state_out(st_out[p]));
        end
    endgenerate

    // Load path: the seed. Tick path: handled inside prime_group_tick.
    // The SEAM is a cross-link applied to the loaded state of the antipodal partner,
    // so it is pure wiring: plate p's Q8 slots are driven from plate (p+3) mod 6.
    generate
        for (p = 0; p < 6; p++) begin : wire_in
            if (SEAM_MODE == 0) begin : isolated
                assign st_in[p] = seed[p*W +: W];
            end else begin : folded
                // every non-Q8 slot is private; the 8 Q8 slots come from p+3
                for (q = 0; q < 120; q++) begin : slot
                    localparam bit IS_SEAM =
                        (q==0)||(q==45)||(q==58)||(q==59)||(q==60)||(q==61)||(q==74)||(q==119);
                    if (IS_SEAM) begin : shared
                        assign st_in[p][q*NB +: NB] = seed[((p+3)%6)*W + q*NB +: NB];
                    end else begin : private_lane
                        assign st_in[p][q*NB +: NB] = seed[p*W + q*NB +: NB];
                    end
                end
            end
        end
    endgenerate

    // READOUT = the seam itself. Registered once so it is a real port, not a probe.
    logic [6*8*NB-1:0] seam_q;
    genvar pp, qq;
    generate
        for (pp = 0; pp < 6; pp++) begin : rd_p
            for (qq = 0; qq < 8; qq++) begin : rd_q
                always_ff @(posedge clk)
                    seam_q[(pp*8+qq)*NB +: NB] <= st_out[pp][q8idx(qq)*NB +: NB];
            end
        end
    endgenerate
    assign seam = seam_q;
endmodule


// ─── level 2: a 6-ring of cells = 36 plates, its own antipodal fold at +3 ────
module icosian_group36 #(
    parameter int NB = 7, parameter int SEAM_MODE = 1
) (
    input  var logic clk, input var logic rst, input var logic load, input var logic enable,
    input  var logic [36*120*NB-1:0] seed,
    output var logic [36*8*NB-1:0]   seam
);
    genvar c;
    generate
        for (c = 0; c < 6; c++) begin : cell_i
            icosian_cell6 #(.NB(NB), .SEAM_MODE(SEAM_MODE)) u (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .seed(seed[c*6*120*NB +: 6*120*NB]),
                .seam(seam[c*6*8*NB  +: 6*8*NB]));
        end
    endgenerate
endmodule


// ─── level 3: a 6-ring of groups = 216 plates ────────────────────────────────
module icosian_array216 #(
    parameter int NB = 7, parameter int SEAM_MODE = 1
) (
    input  var logic clk, input var logic rst, input var logic load, input var logic enable,
    input  var logic [216*120*NB-1:0] seed,
    output var logic [216*8*NB-1:0]   seam
);
    genvar g;
    generate
        for (g = 0; g < 6; g++) begin : grp
            icosian_group36 #(.NB(NB), .SEAM_MODE(SEAM_MODE)) u (
                .clk(clk), .rst(rst), .load(load), .enable(enable),
                .seed(seed[g*36*120*NB +: 36*120*NB]),
                .seam(seam[g*36*8*NB   +: 36*8*NB]));
        end
    endgenerate
endmodule


// ─── OOC synthesis top: minimal I/O so place+route measures the ARRAY ────────
// Seed is generated internally from a counter so there is no 181,440-bit port.
// The seam is reduced to a narrow registered port the same way — but NOT by an XOR
// tree over everything: one selectable seam word, so the reduction is O(1) in plates.
module icosian_216_top #(
    parameter int NB = 7, parameter int SEAM_MODE = 1
) (
    input  var logic           clk,
    input  var logic           rst,
    input  var logic           enable,
    input  var logic [10:0]    sel,      // which of 216*8 seam words to observe
    output var logic [NB-1:0]  seam_word
);
    localparam int NP = 216;
    localparam int W  = 120*NB;

    logic [NB-1:0] ctr;
    always_ff @(posedge clk) ctr <= rst ? '0 : ctr + 1'b1;

    // distinct per-plate seed so no two plates collapse and nothing is trimmed
    logic [NP*W-1:0] seed;
    genvar p, n;
    generate
        for (p = 0; p < NP; p++) begin : mk_p
            for (n = 0; n < 120; n++) begin : mk_n
                // ⛔ FIX 012115Z: the previous line was  ctr ^ p[NB-1:0] ^ n[NB-1:0]
                //   and p truncated to 7 bits, so plates 128..215 were BYTE-IDENTICAL to
                //   plates 0..87 and Vivado merged them. The FF count came out 102,831
                //   against an expected 181,440 -- 57% -- which is how it was caught.
                //   Nodes 0 and 1 now carry the plate id across two slots, so all 216
                //   plate states are distinct and nothing can be merged.
                assign seed[p*W + n*NB +: NB] =
                    (n == 0) ? p[NB-1:0] :
                    (n == 1) ? {{(NB-2){1'b0}}, p[8:NB]} :
                               (ctr ^ n[NB-1:0]);
            end
        end
    endgenerate

    logic loaded;
    always_ff @(posedge clk) loaded <= rst ? 1'b0 : 1'b1;

    logic [NP*8*NB-1:0] seam;
    icosian_array216 #(.NB(NB), .SEAM_MODE(SEAM_MODE)) u (
        .clk(clk), .rst(rst), .load(~loaded), .enable(enable),
        .seed(seed), .seam(seam));

    // O(1) readout: a registered mux, not a reduction tree over 1,728 words
    logic [NB-1:0] sw;
    always_ff @(posedge clk) sw <= seam[sel*NB +: NB];
    assign seam_word = sw;
endmodule

`default_nettype wire
